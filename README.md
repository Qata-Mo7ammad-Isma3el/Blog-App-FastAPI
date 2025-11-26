# Blog App - FastAPI

A simple blog application built with FastAPI backend and vanilla JavaScript frontend.

## Features

- ✅ Create, Read, Update, and Delete blog posts
- ✅ RESTful API with FastAPI
- ✅ SQLite database with SQLModel ORM
- ✅ Modern vanilla JavaScript frontend
- ✅ Responsive design
- ✅ Real-time updates

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLModel** - SQL database ORM built on SQLAlchemy and Pydantic
- **SQLite** - Lightweight database
- **Uvicorn** - ASGI server

### Frontend
- **HTML5** - Structure
- **CSS3** - Styling with gradient design
- **Vanilla JavaScript** - Interactive functionality

## Project Structure

```
Blog-App-FastAPI/
├── main.py           # FastAPI application with API endpoints
├── index.html        # Frontend HTML
├── style.css         # Frontend styles
├── app.js            # Frontend JavaScript
├── requirements.txt  # Python dependencies
├── blog.db           # SQLite database (auto-generated)
└── README.md         # This file
```

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Qata-Mo7ammad-Isma3el/Blog-App-FastAPI.git
   cd Blog-App-FastAPI
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Start the FastAPI server**
   ```bash
   fastapi dev main.py
   ```

2. **Access the application**
   - Frontend: http://localhost:8000/static/index.html
   - API Documentation: http://localhost:8000/docs
   - Alternative API Docs: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/post/` | Create a new blog post |
| GET | `/all_posts/` | Get all blog posts |
| GET | `/get_post/{post_id}` | Get a specific post by ID |
| PUT | `/update_post/{post_id}` | Update an entire post |
| PATCH | `/partial_update_post/{post_id}` | Partially update a post |
| DELETE | `/delete_post/{post_id}` | Delete a post |

## API Examples

### Create a Post
```bash
curl -X POST "http://localhost:8000/post/" \
  -H "Content-Type: application/json" \
  -d '{"title": "My First Post", "text": "This is my first blog post!"}'
```

### Get All Posts
```bash
curl -X GET "http://localhost:8000/all_posts/"
```

### Update a Post
```bash
curl -X PUT "http://localhost:8000/update_post/1" \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title", "text": "Updated content"}'
```

### Delete a Post
```bash
curl -X DELETE "http://localhost:8000/delete_post/1"
```

## Database Schema

### BlogPost Table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key (auto-increment) |
| date | DATETIME | Post creation date (auto-generated) |
| title | VARCHAR | Post title |
| text | VARCHAR | Post content |

## Frontend Features

- **Create Posts**: Fill out the form at the top to create new posts
- **View Posts**: All posts are displayed in a scrollable list
- **Edit Posts**: Click the "Edit" button to modify existing posts
- **Delete Posts**: Click the "Delete" button to remove posts (with confirmation)
- **Refresh**: Manually refresh the posts list with the refresh button
- **Notifications**: Visual feedback for all actions

## Development

### Running in Development Mode
```bash
fastapi dev main.py
```

### Running in Production Mode
```bash
fastapi run main.py
```

## Future Enhancements

- [ ] User authentication and authorization
- [ ] Post categories/tags
- [ ] Search functionality
- [ ] Pagination for large number of posts
- [ ] Rich text editor
- [ ] Image uploads
- [ ] Comments system
- [ ] PostgreSQL for production

## License

This project is open source and available under the MIT License.

## Author

**Qata Mohammad Isma3el**

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
