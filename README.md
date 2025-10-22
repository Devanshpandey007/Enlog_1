# Advanced E-commerce REST API

The **Advanced E-commerce API** is a fully featured backend built using **Django** and **Django REST Framework (DRF)**.  
It provides secure authentication, real-time updates, caching, and atomic transactions — designed for scalability, performance, and developer productivity.

---

##  Table of Contents

1. [Overview](#-overview)
2. [Core Features](#-core-features)
3. [Tech Stack](#-tech-stack)
4. [System Architecture](#-system-architecture)
5. [Installation & Setup](#️-installation--setup)
6. [Environment Configuration](#-environment-configuration)
7. [Database Initialization](#-database-initialization)
8. [Running the Server](#-running-the-server)
9. [API Endpoints](#-api-endpoints)
10. [Real-Time Notifications](#-real-time-notifications)
11. [Caching & Performance](#-caching--performance)
12. [Testing Pages](#-testing-pages)
13. [Development Notes](#-development-notes)
14. [Author](#-author)

---

##  Overview

This RESTful API powers an advanced **E-commerce platform** with the following objectives:
- Provide secure, token-based user authentication.
- Enable high-performance product listings with Redis caching.
- Support real-time WebSocket notifications for order updates.
- Guarantee transactional consistency during order placement.
- Deliver optimized queries and pagination for large datasets.

---

## Core Features

| **Feature** | **Implementation Details** |
|--------------|-----------------------------|
| **Authentication** | JWT-based authentication using **SimpleJWT** for secure user registration and login. |
| **User Profiles** | Authenticated users can view and update their profile information. |
| **Product Management** | Admin users can perform full CRUD on products and categories. Public users can browse and filter. |
| **Caching** | Product and category lists cached in **Redis** (TTL: 1 hour) for high-speed retrieval. |
| **Real-Time Updates** | Uses **Django Channels** (Redis as Channel Layer) to push live order status notifications. |
| **Transactions** | Atomic order placement with `@transaction.atomic` and `select_for_update()` to avoid race conditions. |
| **Pagination & Filtering** | DRF pagination (10 items/page) and filtering by category, price range, and stock availability. |

---

##  Tech Stack

- **Backend Framework:** Django, Django REST Framework  
- **Authentication:** SimpleJWT (Access/Refresh Tokens)  
- **Database:** PostgreSQL (Recommended) / SQLite (Development)  
- **Caching & Channels:** Redis  
- **WebSocket Communication:** Django Channels  
- **Server:** ASGI (Daphne or Uvicorn)  
- **Environment Management:** Python-dotenv  

---

##  System Architecture
Client (Frontend)
↓
Django REST API (HTTP)
↓
PostgreSQL (Data)
↕
Redis (Cache + Channels)
↕
WebSocket Layer (Real-time Notifications)


---

##  Installation & Setup

### Prerequisites

Before installation, ensure the following are installed:
- Python **3.8+**
- Redis Server (running on port `6379`)
- PostgreSQL (or SQLite for testing)
- Git

---

### 1️ Clone the Repository

git clone <your-repository-url>
cd <your-project-root>
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt



##  API Endpoints

All primary API endpoints are served at the root URL level (e.g., `/register/`).

| Endpoint | Method | Description | Access |
|-----------|--------|--------------|---------|
| `/register/` | POST | User registration | Public |
| `/token/` | POST | Obtain JWT tokens (access & refresh) | Public |
| `/profile/` | GET | Retrieve authenticated user’s profile | Authenticated |
| `/profile/` | PUT, PATCH | Update authenticated user’s profile | Authenticated |
| `/products/` | GET | Get paginated & cached product list with filters (category, price range, stock) | Public |
| `/products/` | POST | Create a new product | Admin |
| `/products/<id>/` | GET | Retrieve single product details | Public |
| `/products/<id>/` | PUT, PATCH | Update product details | Admin |
| `/products/<id>/` | DELETE | Delete a product | Admin |
| `/categories/` | GET | List all categories (cached) | Public |
| `/categories/` | POST | Create a new category | Admin |
| `/categories/<id>/` | PUT, PATCH | Update category details | Admin |
| `/categories/<id>/` | DELETE | Delete category | Admin |
| `/order/place/` | POST | Place an order (atomic transaction with stock reduction) | Authenticated |
| `/orders/` | GET | Retrieve user’s order history | Authenticated |
| `/orders/<id>/` | GET | Retrieve order details | Authenticated |
| `/orders/<id>/update-status/` | PATCH | Update order status | Admin |
| `/ws/notifications/` | WebSocket | Real-time notifications for order status updates | Authenticated |

