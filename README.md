# Keycloak Demo

This is a demo of using Keycloak with FastAPI and React.

## Overview

### Containers

| Container | Description | URL |
| :--- | :--- | :--- |
| **backend** | FastAPI application | http://localhost:8000 |
| **frontend** | React application | http://localhost:3000 |
| **keycloak** | Identity and access management server | http://localhost:8080 |


### Authentication Flow

1. User visits http://localhost:3000
2. User is redirected to http://localhost:8080
3. User logs in
4. User is redirected back to http://localhost:3000
5. User is authenticated
6. User sends a request to http://localhost:8000 with Authorization header
7. Backend validates the token using Keycloak public key
8. Backend returns the data

*Steps 1-5 are completely managed by `react-oidc-context`*

## Getting Started

Install docker if you haven't already. Then run:

```bash
docker compose up --build -d
```
(If you have an older version of docker, use `docker-compose` instead of `docker compose`)

Click on "Login" and use the preconfigured user `testuser`:`password`

Click on the button to call secure API.

### Keycloak

Visit http://localhost:8080 to access Keycloak.

Login with `admin`:`admin`

Navigate to realm `demo`, and take a look at the clients & users.
