// API Base URL
const API_URL = 'http://localhost:8000';

// DOM Elements
const createPostForm = document.getElementById('createPostForm');
const editPostForm = document.getElementById('editPostForm');
const postsContainer = document.getElementById('postsContainer');
const refreshBtn = document.getElementById('refreshBtn');
const editModal = document.getElementById('editModal');
const closeModal = document.querySelector('.close');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadAllPosts();
    setupEventListeners();
});

// Event Listeners
function setupEventListeners() {
    createPostForm.addEventListener('submit', handleCreatePost);
    editPostForm.addEventListener('submit', handleEditPost);
    refreshBtn.addEventListener('click', loadAllPosts);
    closeModal.addEventListener('click', () => editModal.style.display = 'none');
    window.addEventListener('click', (e) => {
        if (e.target === editModal) {
            editModal.style.display = 'none';
        }
    });
}

// Fetch all posts
async function loadAllPosts() {
    try {
        postsContainer.innerHTML = '<p class="loading">Loading posts...</p>';
        const response = await fetch(`${API_URL}/all_posts/`);
        
        if (!response.ok) {
            throw new Error('Failed to fetch posts');
        }
        
        const posts = await response.json();
        displayPosts(posts);
    } catch (error) {
        console.error('Error loading posts:', error);
        postsContainer.innerHTML = `
            <p class="no-posts">
                ❌ Error loading posts. Make sure the FastAPI server is running.
            </p>
        `;
    }
}

// Display posts
function displayPosts(posts) {
    if (posts.length === 0) {
        postsContainer.innerHTML = '<p class="no-posts">No posts yet. Create your first post above!</p>';
        return;
    }

    postsContainer.innerHTML = posts.map(post => `
        <div class="post-card" data-id="${post.id}">
            <div class="post-header">
                <div>
                    <h3 class="post-title">${escapeHtml(post.title)}</h3>
                    <p class="post-date">📅 ${formatDate(post.date)}</p>
                </div>
            </div>
            <p class="post-text">${escapeHtml(post.text)}</p>
            <div class="post-actions">
                <button class="btn btn-edit" onclick="openEditModal(${post.id})">✏️ Edit</button>
                <button class="btn btn-delete" onclick="handleDeletePost(${post.id})">🗑️ Delete</button>
            </div>
        </div>
    `).join('');
}

// Create new post
async function handleCreatePost(e) {
    e.preventDefault();
    
    const formData = new FormData(createPostForm);
    const postData = {
        title: formData.get('title'),
        text: formData.get('text')
    };

    try {
        const response = await fetch(`${API_URL}/post/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(postData)
        });

        if (!response.ok) {
            throw new Error('Failed to create post');
        }

        const newPost = await response.json();
        console.log('Post created:', newPost);
        
        // Reset form and reload posts
        createPostForm.reset();
        await loadAllPosts();
        
        // Show success message
        showNotification('✅ Post created successfully!');
    } catch (error) {
        console.error('Error creating post:', error);
        showNotification('❌ Failed to create post', 'error');
    }
}

// Open edit modal
async function openEditModal(postId) {
    try {
        const response = await fetch(`${API_URL}/get_post/${postId}`);
        
        if (!response.ok) {
            throw new Error('Failed to fetch post');
        }
        
        const post = await response.json();
        
        // Populate form
        document.getElementById('editPostId').value = post.id;
        document.getElementById('editTitle').value = post.title;
        document.getElementById('editText').value = post.text;
        
        // Show modal
        editModal.style.display = 'block';
    } catch (error) {
        console.error('Error loading post:', error);
        showNotification('❌ Failed to load post', 'error');
    }
}

// Handle edit post
async function handleEditPost(e) {
    e.preventDefault();
    
    const postId = document.getElementById('editPostId').value;
    const formData = new FormData(editPostForm);
    const postData = {
        title: formData.get('title'),
        text: formData.get('text')
    };

    try {
        const response = await fetch(`${API_URL}/update_post/${postId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(postData)
        });

        if (!response.ok) {
            throw new Error('Failed to update post');
        }

        const updatedPost = await response.json();
        console.log('Post updated:', updatedPost);
        
        // Close modal and reload posts
        editModal.style.display = 'none';
        await loadAllPosts();
        
        showNotification('✅ Post updated successfully!');
    } catch (error) {
        console.error('Error updating post:', error);
        showNotification('❌ Failed to update post', 'error');
    }
}

// Delete post
async function handleDeletePost(postId) {
    if (!confirm('Are you sure you want to delete this post?')) {
        return;
    }

    try {
        const response = await fetch(`${API_URL}/delete_post/${postId}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            throw new Error('Failed to delete post');
        }

        const result = await response.json();
        console.log('Post deleted:', result);
        
        await loadAllPosts();
        showNotification('✅ Post deleted successfully!');
    } catch (error) {
        console.error('Error deleting post:', error);
        showNotification('❌ Failed to delete post', 'error');
    }
}

// Utility Functions
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showNotification(message, type = 'success') {
    // Create notification element
    const notification = document.createElement('div');
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 25px;
        background: ${type === 'success' ? '#28a745' : '#dc3545'};
        color: white;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        z-index: 10000;
        font-weight: 600;
        animation: slideIn 0.3s ease-out;
    `;
    
    document.body.appendChild(notification);
    
    // Remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(400px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);
