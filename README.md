# DigIT – Smart Transport Queue Monitoring System

## Overview

DigIT is a cloud-native AI-powered transportation monitoring platform that analyzes passenger queues, group sizes, and baggage counts using computer vision. The system processes images uploaded from cameras, performs AI inference using YOLO, stores analytics in PostgreSQL, and presents real-time insights through a React dashboard running on Kubernetes.

---

## Architecture

```text
Camera
   │
   ▼
Amazon S3
   │
   ▼
AWS Lambda
   │
   ▼
Amazon SQS
   │
   ▼
Amazon EKS
   ├── Digit Worker Pods
   ├── Analytics Service
   ├── Dashboard Service
   └── PostgreSQL
           │
           ▼
      React Dashboard

Monitoring:
Prometheus + Grafana
```

---

## Features

* AI-powered people detection using YOLO
* Passenger queue monitoring
* Group detection
* Baggage counting
* Taxi demand estimation
* Real-time analytics dashboard
* Kubernetes-native deployment
* AWS cloud integration
* Monitoring with Grafana and Prometheus

---

## Technology Stack

### Frontend

* Next.js
* React
* Tailwind CSS

### Backend

* FastAPI
* Python

### AI

* YOLOv8
* OpenCV

### Database

* PostgreSQL

### Cloud Services

* Amazon S3
* AWS Lambda
* Amazon SQS
* Amazon ECR
* Amazon EKS

### Observability

* Prometheus
* Grafana

---

## AWS Workflow

### 1. Image Upload

Images are uploaded to an S3 bucket.

### 2. Lambda Trigger

S3 events trigger a Lambda function.

### 3. Queue Processing

Lambda sends image metadata to Amazon SQS.

### 4. Worker Processing

Worker pods consume messages from SQS and:

* Download images from S3
* Run YOLO detection
* Count people
* Count groups
* Count baggage

### 5. Analytics

Detection results are sent to the Analytics Service.

### 6. Data Storage

Analytics data is stored in PostgreSQL.

### 7. Dashboard

The React dashboard displays:

* People waiting
* Groups detected
* Baggage count
* Estimated taxis needed
* Demand level

---

## Kubernetes Components

### Digit Worker

Consumes SQS messages and performs AI inference.

### Analytics Service

Processes detection results and stores them in PostgreSQL.

### PostgreSQL

Stores queue analytics.

### Dashboard

Displays operational metrics and transportation insights.

### Monitoring

Prometheus collects metrics.

Grafana visualizes:

* CPU usage
* Memory usage
* Pod health
* Cluster metrics

---

## API Endpoints

### Latest Queue Data

```http
GET /latest
```

### Historical Metrics

```http
GET /metrics
```

### Station Information

```http
GET /stations
```

### Demand Predictions

```http
GET /predictions
```

### Submit Analytics

```http
POST /analytics
```

---

## Deployment

### Build Dashboard

```bash
docker build -t digit-dashboard .
```

### Push to ECR

```bash
docker tag digit-dashboard:latest <ECR_REPOSITORY>
docker push <ECR_REPOSITORY>
```

### Deploy to Kubernetes

```bash
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl apply -f ingress.yaml
```

---

## Monitoring

### Access Grafana

```bash
kubectl port-forward svc/monitoring-grafana 3000:80 -n monitoring
```

Open:

```text
http://localhost:3000
```

### Access Prometheus

```bash
kubectl port-forward svc/monitoring-kube-prometheus-prometheus 9090:9090 -n monitoring
```

Open:

```text
http://localhost:9090
```

---

## Future Enhancements

* Real-time video stream processing
* WebSocket-based live dashboard updates
* Advanced queue prediction models
* Multi-station support
* Edge AI deployment on Raspberry Pi
* Integration with public transportation systems

---

## Author

Shannon Smith

Cloud Computing | Kubernetes | AI | AWS
