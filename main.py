#> Create pyproject.toml
#> pip install poetry
#> poetry init

#### using uv
#> uv init

from fastapi import FastAPI, HTTPException, Body, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from sqlmodel import Field, Session, SQLModel, create_engine, select
from datetime import datetime
from typing import Optional, Annotated
#> from pydantic import Field SQLmodel is built on top of pydantic so Field is imported from sqlmodel

#> when a request comes into our FastAPI app we want to create an instance of a python class that 
#> descries the object we want to work with 
#> in this case, we'll create Blogpost instance
#> we will then (if were in the post request) talk to the database and create a new row in a Blogpost table 

#> there will be be 1-to-1 relationship between our instance in python and the row in the BlogPost table.

#> when we request a particular blog post, our GET method will request the right row from the database, and 
#> and we'll turn that into an instance of BlogPost, and then return that instance to the caller. 

## JSON -> BlogPost -> SQL #> request
## SQL -> Blogpost -> JSON #> response

#> lets setup our database definitions 
#! Notes
#code: table=True means that this class is going to be a table in the database
#code: primary_key=True means that this column must be unique and must exist for every row in the table
#code: Optional[int] means that this attribute can either be an int or None 

#? default vs. default_factory
### default
#> • Value Type: A fixed, static value.
#> • When Calculated: Evaluated once when the class is defined.
#> • Best For: Simple static values like `0`, `"Unknown"`, `False`, or `None`.

### default_factory
#> • Value Type: A function that is called to generate the value.
#> • When Calculated: Runs every time a new instance of the class is created.
#> • Best For: Dynamic or mutable values such as:
#>     • the current time
#>     • unique IDs
#>     • lists, dictionaries, or any object that must be freshly created for each instance



#> every attribute i define in this class is going to be a column in the SQL table.
class BlogPost(SQLModel, table=True):
    # id: Annotated[
    #     Optional[int], #> The type is Optional[int]
    #     Field(default=None, primary_key=True) #> The metadata/Field settings
    # ]
    id: Optional[int] = Field(default=None, primary_key=True)
    date: Annotated[
        datetime, #> The type is datetime
        Field(default_factory=datetime.now) #> The metadata/Field settings
    ]
    title: Annotated[str, Field()]
    text: Annotated[str, Field()]

## database setup
#! Notes:
#> for this project ill use SQLite as the database
#> but for future projects ill use PostgreSQL
#code: create_engine() establishes the connection object.
#code: • echo=True When you set echo=True, every piece of SQL code that SQLModel/SQLAlchemy generates and sends to
#code:        the database (like CREATE TABLE, SELECT, INSERT, etc.) will be printed to your console. 
#code:        It's highly recommended when you are first learning or debugging.



sqllite_url='sqlite:///blog.db'
#> the engine is treated as the session provider to the database 
engine = create_engine(sqllite_url, echo=True)

## function to create the database and tables
#> this function simply says i want to create all the tables that were registered assuming that they haven't been created yet
def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    
    print('*' * 70)
    print("#!------ Application starting up: Creating database and tables... ------!#")
    print('*' * 70)
    create_db_and_tables()
    ## thats what happened in the database
    #>     CREATE TABLE blogpost (
    #>         id INTEGER NOT NULL,
    #>         date DATETIME NOT NULL,
    #>         title VARCHAR NOT NULL,
    #>         text VARCHAR NOT NULL,
    #>         PRIMARY KEY (id)
    #> )
    #> The 'yield' pauses the function and starts serving the app
    ## workflow yield
    #> 1. Returns a Generator Object
    #> 2. Pauses and Saves State
    #> 3. Returns a Value
    #> 4. Resumes Execution
    #> 5. Stops Iteration
    yield 
    
    #> For example, closing a database connection pool if you had one
    print('*' * 70)
    print("#!------ Application shutting down: Cleanup tasks... ------!#")
    print('*' * 70)




app = FastAPI(lifespan=lifespan) #> create my fastapi app instance 

# Configure CORS to allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (HTML, CSS, JS)
app.mount("/static", StaticFiles(directory=".", html=True), name="static") 

#> this means that when the app starts up, it will call this function to create the database and tables
#> on_event is the old way of doing this, the new way is to use lifespan events ill implement that before the app  
#// @app.on_event('startup')
#// def on_startup():
#//     create_db_and_tables()

@app.post('/post/', response_model=BlogPost, tags=["Blog Posts"])
def create_post(
    post:Annotated[
            BlogPost,
            Body(
                title="Blog Post Data",
                description="The complete data structure for a new blog post entry.",
                examples=[
                    {
                        "title": "My First Blog Post",
                        "text": "This is the content of my very first post."
                    }
                ]
            )
        ]
    ):
    with Session(engine) as session:
        session.add(post) #> insert a new row into the database, based on our instance of BlogPost 
        session.commit() #> commit the transaction to save the changes to the database
        session.refresh(post) #> refresh the instance with the data from the database (like getting the auto-generated ID)
        return post
    ## and thats what happened behind the scenes
    #> 1. BEGIN (implicit)
    #> 2. INSERT INTO blogpost (date, title, text) VALUES (?, ?, ?)
    #> 3. [generated in 0.00134s] ('2025-11-26 11:54:28.681722', 'My First Blog Post', 'This is the content of my very first post.')
    #> 4. COMMIT
    #> 5. SELECT blogpost.id, blogpost.date, blogpost.title, blogpost.text
    #>    FROM blogpost
    #>    WHERE blogpost.id = ?
    #> 6. [generated in 0.00065s] (1,)
    #> 7. ROLLBACK

# get all Blog Posts
@app.get('/all_posts/', response_model=list[BlogPost], tags=["Blog Posts"])
def read_all_posts():
    with Session(engine) as session:
        statement = select(BlogPost)
        results = session.exec(statement)
        posts = results.all()
        return posts

@app.get('/get_post/{post_id}', response_model=BlogPost, tags=["Blog Posts"])
def read_post(post_id: int):
    with Session(engine) as session:
        post = session.get(BlogPost, post_id)
        if not post:
            raise HTTPException(status_code=404, detail="Post not found {post_id}")
        return post

@app.put('/update_post/{post_id}', response_model=BlogPost, tags=["Blog Posts"])
def update_post(post_id:int, updated_post:BlogPost):
    with Session(engine) as session:
        post = session.get(BlogPost, post_id)
        if not post:
            raise HTTPException(status_code=404, detail="Post not found {post_id}")
        post.title = updated_post.title
        post.text = updated_post.text
        session.add(post)
        session.commit()
        session.refresh(post)
        return post

@app.patch('/partial_update_post/{post_id}', response_model=BlogPost, tags=["Blog Posts"])
def partial_update_post(post_id:int, updated_post:BlogPost):
    with Session(engine) as session:
        post = session.get(BlogPost, post_id)
        if not post:
            raise HTTPException(status_code=404, detail="Post not found {post_id}")
        if updated_post.title:
            post.title = updated_post.title
        if updated_post.text:
            post.text = updated_post.text
        session.add(post)
        session.commit()
        session.refresh(post)
        return post

@app.delete('/delete_post/{post_id}', response_model=dict, tags=["Blog Posts"])
def delete_post(post_id:int):
    with Session(engine) as session:
        post = session.get(BlogPost, post_id)
        if not post:
            raise HTTPException(status_code=404, detail="Post not found {post_id}")
        session.delete(post)
        session.commit()
        return {"detail": f"Post with id {post_id} deleted successfully."}