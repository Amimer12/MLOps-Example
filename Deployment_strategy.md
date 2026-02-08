# 🚀 MLOps Deployment Guide - Docker & Kubernetes

Complete guide for deploying versioned ML models with Docker and Kubernetes.

---

## 📋 Table of Contents

- [Version Strategy](#version-strategy)
- [Docker Deployment](#docker-deployment)
- [Kubernetes Deployment](#kubernetes-deployment)
- [Update & Rollback](#update--rollback)
- [Monitoring](#monitoring)
- [CI/CD Automation](#cicd-automation)
- [Free Deployment Options](#free-deployment-options)
- [Quick Reference](#quick-reference)

---

## 🏷️ Version Strategy

### Model Versioning

```bash
# Train new model with version
python src/train.py --data data/new_data.csv --version v1.1.0

# List all models
python src/promote_model.py list

# Promote to production
python src/promote_model.py production --version v1.1.0
```

### Version Format
- Model Version: `v1.1.0`, `v1.2.0`, `v2.0.0`
- Docker Image: `1.1.0`, `1.2.0`, `2.0.0`
- Tag: `latest` (always points to newest)

---

## 🐳 Docker Deployment

### Build Versioned Images

```bash
# Set version variables
export MODEL_VERSION=v1.1.0
export APP_VERSION=1.1.0

# Build image
docker build \
  --build-arg MODEL_VERSION=${MODEL_VERSION} \
  --build-arg APP_VERSION=${APP_VERSION} \
  -t taxi-prediction-api:${APP_VERSION} \
  -t taxi-prediction-api:latest \
  .

# Verify build
docker images | grep taxi-prediction
```

### Push to Docker Hub

```bash
# Login
docker login

# Tag for Docker Hub
docker tag taxi-prediction-api:1.1.0 yourusername/taxi-prediction-api:1.1.0
docker tag taxi-prediction-api:1.1.0 yourusername/taxi-prediction-api:latest

# Push
docker push yourusername/taxi-prediction-api:1.1.0
docker push yourusername/taxi-prediction-api:latest
```

### Push to AWS ECR

```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  123456789.dkr.ecr.us-east-1.amazonaws.com

# Tag for ECR
docker tag taxi-prediction-api:1.1.0 \
  123456789.dkr.ecr.us-east-1.amazonaws.com/taxi-prediction-api:1.1.0

# Push to ECR
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/taxi-prediction-api:1.1.0
```

### Push to Google Container Registry

```bash
# Configure Docker for GCR
gcloud auth configure-docker

# Tag for GCR
docker tag taxi-prediction-api:1.1.0 gcr.io/project-id/taxi-prediction-api:1.1.0

# Push to GCR
docker push gcr.io/project-id/taxi-prediction-api:1.1.0
```

### Run Locally

```bash
# Run specific version
docker run -p 8000:8000 taxi-prediction-api:1.1.0

# Run latest
docker run -p 8000:8000 taxi-prediction-api:latest

# Run with environment variables
docker run -p 8000:8000 \
  -e MODEL_VERSION=v1.1.0 \
  -e LOG_LEVEL=INFO \
  taxi-prediction-api:1.1.0
```

---

## ☸️ Kubernetes Deployment

### Prerequisites

```bash
# Install kubectl
# Windows (Chocolatey)
choco install kubernetes-cli

# Mac
brew install kubectl

# Linux
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"

# Verify installation
kubectl version --client
```

### Initial Deployment

```bash
# Create namespace
kubectl apply -f k8s/namespace.yaml

# Deploy ConfigMap
kubectl apply -f k8s/configmap.yaml

# Deploy application
kubectl apply -f k8s/deployment.yaml

# Create service
kubectl apply -f k8s/service.yaml

# Setup autoscaling
kubectl apply -f k8s/hpa.yaml

# Deploy everything at once
kubectl apply -f k8s/
```

### Verify Deployment

```bash
# Check namespace
kubectl get ns ml-prediction

# Check pods
kubectl get pods -n ml-prediction

# Check service
kubectl get svc -n ml-prediction

# Check deployment
kubectl get deployment -n ml-prediction

# Check autoscaler
kubectl get hpa -n ml-prediction

# Full status
kubectl get all -n ml-prediction
```

### Get Service Endpoint

```bash
# Get external IP (LoadBalancer)
kubectl get svc taxi-prediction-service -n ml-prediction

# Access API
# http://<EXTERNAL-IP>/docs
# http://<EXTERNAL-IP>/health
```

---

## 🔄 Update & Rollback

### Update to New Version

**Method 1: Update image directly**
```bash
# Update deployment image
kubectl set image deployment/taxi-prediction-api \
  api=yourusername/taxi-prediction-api:1.2.0 \
  -n ml-prediction

# Watch rollout
kubectl rollout status deployment/taxi-prediction-api -n ml-prediction
```

**Method 2: Edit and apply YAML**
```bash
# Edit k8s/deployment.yaml (change image version to 1.2.0)

# Apply changes
kubectl apply -f k8s/deployment.yaml

# Monitor rollout
kubectl rollout status deployment/taxi-prediction-api -n ml-prediction
```

**Method 3: Use deployment script**
```bash
# Make script executable
chmod +x scripts/deploy.sh

# Deploy new version
./scripts/deploy.sh v1.2.0 1.2.0
```

### Complete Update Workflow

```bash
# 1. Train new model
python src/train.py --data data/new_data.csv --version v1.2.0

# 2. Promote to production
python src/promote_model.py production --version v1.2.0

# 3. Build Docker image
docker build \
  --build-arg MODEL_VERSION=v1.2.0 \
  --build-arg APP_VERSION=1.2.0 \
  -t yourusername/taxi-prediction-api:1.2.0 .

# 4. Push to registry
docker push yourusername/taxi-prediction-api:1.2.0

# 5. Update Kubernetes
kubectl set image deployment/taxi-prediction-api \
  api=yourusername/taxi-prediction-api:1.2.0 \
  -n ml-prediction

# 6. Verify deployment
kubectl rollout status deployment/taxi-prediction-api -n ml-prediction
```

### Rollback

```bash
# View rollout history
kubectl rollout history deployment/taxi-prediction-api -n ml-prediction

# Rollback to previous version
kubectl rollout undo deployment/taxi-prediction-api -n ml-prediction

# Rollback to specific revision
kubectl rollout undo deployment/taxi-prediction-api \
  --to-revision=2 \
  -n ml-prediction

# Check rollback status
kubectl rollout status deployment/taxi-prediction-api -n ml-prediction
```

---

## 📊 Monitoring

### View Logs

```bash
# All pods
kubectl logs -f deployment/taxi-prediction-api -n ml-prediction

# Specific pod
kubectl logs -f <pod-name> -n ml-prediction

# Previous logs (if pod crashed)
kubectl logs --previous <pod-name> -n ml-prediction

# Last 100 lines
kubectl logs --tail=100 deployment/taxi-prediction-api -n ml-prediction
```

### Watch Resources

```bash
# Watch pods
kubectl get pods -n ml-prediction -w

# Watch deployment
kubectl get deployment taxi-prediction-api -n ml-prediction -w

# Watch HPA
kubectl get hpa -n ml-prediction -w
```

### Describe Resources

```bash
# Describe deployment
kubectl describe deployment taxi-prediction-api -n ml-prediction

# Describe pod
kubectl describe pod <pod-name> -n ml-prediction

# Describe service
kubectl describe svc taxi-prediction-service -n ml-prediction
```

### Execute Commands in Pod

```bash
# Get shell access
kubectl exec -it <pod-name> -n ml-prediction -- /bin/bash

# Run Python command
kubectl exec -it <pod-name> -n ml-prediction -- python --version

# Check model files
kubectl exec -it <pod-name> -n ml-prediction -- ls -la models/
```

### Port Forwarding (Local Testing)

```bash
# Forward service port
kubectl port-forward svc/taxi-prediction-service 8000:80 -n ml-prediction

# Access at http://localhost:8000
```

---

## 🤖 CI/CD Automation

### GitHub Actions Setup

1. Add secrets to GitHub repository:
   - `DOCKER_USERNAME`
   - `DOCKER_PASSWORD`
   - `KUBE_CONFIG` (base64 encoded kubeconfig)

2. Create tag and push:
```bash
git tag v1.2.0
git push origin v1.2.0
```

3. GitHub Actions will automatically:
   - Build Docker image
   - Push to registry
   - Deploy to Kubernetes

### Manual Trigger

```bash
# Trigger workflow manually
gh workflow run deploy.yml
```

### View Workflow Status

```bash
# List workflows
gh workflow list

# View workflow runs
gh run list

# Watch specific run
gh run watch
```

---

## 💰 Free Deployment Options

### 1. **Minikube (Local Kubernetes)**

**Best for**: Development, testing, learning

```bash
# Install Minikube
# Windows (Chocolatey)
choco install minikube

# Mac
brew install minikube

# Start cluster
minikube start --memory=4096 --cpus=2

# Enable addons
minikube addons enable metrics-server
minikube addons enable ingress

# Deploy your app
kubectl apply -f k8s/

# Access service
minikube service taxi-prediction-service -n ml-prediction

# Get URL
minikube service taxi-prediction-service -n ml-prediction --url

# Stop cluster
minikube stop

# Delete cluster
minikube delete
```

**Pros**: 
- ✅ Free
- ✅ Full Kubernetes features
- ✅ No internet required

**Cons**:
- ❌ Local only (not accessible online)
- ❌ Single node

---

### 2. **Docker Desktop Kubernetes**

**Best for**: Local development on Windows/Mac

```bash
# Enable in Docker Desktop settings
# Settings → Kubernetes → Enable Kubernetes

# Deploy
kubectl apply -f k8s/

# Access
kubectl port-forward svc/taxi-prediction-service 8000:80 -n ml-prediction
```

**Pros**:
- ✅ Free
- ✅ Easy setup
- ✅ Integrated with Docker

**Cons**:
- ❌ Local only
- ❌ Limited resources

---

### 3. **Google Kubernetes Engine (GKE) - Free Tier**

**Best for**: Production, public access

**Free Credits**: $300 for 90 days + Always Free tier

```bash
# Install gcloud CLI
# https://cloud.google.com/sdk/docs/install

# Login
gcloud auth login

# Set project
gcloud config set project PROJECT_ID

# Create free cluster (1 node, e2-small)
gcloud container clusters create taxi-prediction-cluster \
  --zone=us-central1-a \
  --num-nodes=1 \
  --machine-type=e2-small \
  --disk-size=10GB

# Get credentials
gcloud container clusters get-credentials taxi-prediction-cluster \
  --zone=us-central1-a

# Deploy
kubectl apply -f k8s/

# Get external IP
kubectl get svc taxi-prediction-service -n ml-prediction

# Delete cluster (when done)
gcloud container clusters delete taxi-prediction-cluster --zone=us-central1-a
```

**Pros**:
- ✅ $300 free credits
- ✅ Public access
- ✅ Auto-scaling
- ✅ Production-ready

**Cons**:
- ❌ Credit card required
- ❌ Costs after free tier

**Estimated Costs** (after free tier):
- 1 e2-small node: ~$15/month
- Load balancer: ~$20/month

---

### 4. **AWS EKS (Free Tier)**

**Best for**: AWS ecosystem

**Free Credits**: 750 hours/month for 12 months (t2.micro/t3.micro)

```bash
# Install eksctl
# https://eksctl.io/

# Create cluster
eksctl create cluster \
  --name taxi-prediction \
  --region us-east-1 \
  --nodes 1 \
  --node-type t3.small

# Update kubeconfig
aws eks update-kubeconfig --name taxi-prediction --region us-east-1

# Deploy
kubectl apply -f k8s/

# Get endpoint
kubectl get svc taxi-prediction-service -n ml-prediction

# Delete cluster
eksctl delete cluster --name taxi-prediction --region us-east-1
```

**Pros**:
- ✅ 12 months free tier
- ✅ AWS integration
- ✅ Enterprise features

**Cons**:
- ❌ EKS control plane: $0.10/hour (~$73/month)
- ❌ Complex setup
- ❌ Credit card required

---

### 5. **Azure Kubernetes Service (AKS) - Free Tier**

**Best for**: Azure ecosystem

**Free Credits**: $200 for 30 days

```bash
# Install Azure CLI
# https://docs.microsoft.com/en-us/cli/azure/install-azure-cli

# Login
az login

# Create resource group
az group create --name taxi-prediction-rg --location eastus

# Create AKS cluster
az aks create \
  --resource-group taxi-prediction-rg \
  --name taxi-prediction-cluster \
  --node-count 1 \
  --node-vm-size Standard_B2s \
  --generate-ssh-keys

# Get credentials
az aks get-credentials \
  --resource-group taxi-prediction-rg \
  --name taxi-prediction-cluster

# Deploy
kubectl apply -f k8s/

# Get endpoint
kubectl get svc taxi-prediction-service -n ml-prediction

# Delete resources
az group delete --name taxi-prediction-rg --yes
```

**Pros**:
- ✅ $200 free credits
- ✅ No charge for control plane
- ✅ Good documentation

**Cons**:
- ❌ Credit card required
- ❌ 30-day credit limit

---

### 6. **Oracle Cloud (Always Free)**

**Best for**: True free tier

**Free Forever**:
- 2 AMD-based VMs (1/8 OCPU, 1GB RAM each)
- OR 4 ARM-based VMs (Ampere A1, 24GB RAM total)

```bash
# Install OCI CLI
# https://docs.oracle.com/en-us/iaas/Content/API/SDKDocs/cliinstall.htm

# Create Kubernetes cluster (free tier)
# Use OCI Console or Terraform

# Access cluster
export KUBECONFIG=~/kubeconfig

# Deploy
kubectl apply -f k8s/
```

**Pros**:
- ✅ Always free (no time limit)
- ✅ No credit card required (for always free)
- ✅ 4 ARM VMs with 24GB RAM

**Cons**:
- ❌ Limited to 2 regions
- ❌ Slower provisioning
- ❌ Requires manual K8s setup

---

### 7. **Kind (Kubernetes in Docker)**

**Best for**: CI/CD testing, quick experiments

```bash
# Install Kind
# Windows (Chocolatey)
choco install kind

# Mac
brew install kind

# Create cluster
kind create cluster --name taxi-prediction

# Load local image
kind load docker-image taxi-prediction-api:latest --name taxi-prediction

# Deploy
kubectl apply -f k8s/

# Port forward
kubectl port-forward svc/taxi-prediction-service 8000:80 -n ml-prediction

# Delete cluster
kind delete cluster --name taxi-prediction
```

**Pros**:
- ✅ Completely free
- ✅ Fast startup
- ✅ Great for CI/CD

**Cons**:
- ❌ Local only
- ❌ No persistent storage

---

### 8. **Railway.app (Free Tier)**

**Best for**: Simple deployments without Kubernetes

**Free Tier**: $5/month credit

```bash
# Install Railway CLI
npm i -g @railway/cli

# Login
railway login

# Initialize project
railway init

# Deploy
railway up

# Get URL
railway domain
```

**Pros**:
- ✅ $5 monthly credit
- ✅ Easy deployment
- ✅ Public URL

**Cons**:
- ❌ Not Kubernetes
- ❌ Limited to $5/month
- ❌ Requires GitHub

---

### 9. **Render (Free Tier)**

**Best for**: Web services without K8s

**Free Tier**: Web services with limitations

```bash
# Deploy via GitHub integration
# 1. Connect GitHub repo
# 2. Select Dockerfile
# 3. Deploy automatically
```

**Pros**:
- ✅ Free tier available
- ✅ Auto-deploy from GitHub
- ✅ HTTPS included

**Cons**:
- ❌ Not Kubernetes
- ❌ Spins down after inactivity
- ❌ Limited resources

---

### 10. **Fly.io (Free Tier)**

**Best for**: Global edge deployment

**Free Tier**: 
- 3 shared-cpu VMs
- 3GB persistent storage

```bash
# Install flyctl
# https://fly.io/docs/hands-on/install-flyctl/

# Login
fly auth login

# Launch app
fly launch

# Deploy
fly deploy

# View app
fly open
```

**Pros**:
- ✅ Free tier (3 VMs)
- ✅ Global deployment
- ✅ Easy to use

**Cons**:
- ❌ Not Kubernetes
- ❌ Credit card required

---

## 🏆 Best Free Options Comparison

| Platform | Cost | Duration | Public Access | Kubernetes | Setup |
|----------|------|----------|---------------|------------|-------|
| **Minikube** | Free | Forever | ❌ | ✅ | Easy |
| **Docker Desktop** | Free | Forever | ❌ | ✅ | Easy |
| **GKE** | $300 credit | 90 days | ✅ | ✅ | Medium |
| **Oracle Cloud** | Free | Forever | ✅ | ⚠️ Manual | Hard |
| **Railway** | $5/month | Forever | ✅ | ❌ | Easy |
| **Fly.io** | Free (3 VMs) | Forever | ✅ | ❌ | Easy |

---

## 🎯 Recommended Free Setup

### For Learning (Local)
```bash
# Use Minikube
minikube start
kubectl apply -f k8s/
minikube service taxi-prediction-service -n ml-prediction
```

### For Testing (Public Access)
```bash
# Use GKE Free Trial
gcloud container clusters create test-cluster --num-nodes=1 --machine-type=e2-small
kubectl apply -f k8s/
```

### For Production (Budget-Friendly)
```bash
# Use Oracle Cloud Always Free
# 4 ARM VMs with 24GB RAM - setup manual K8s cluster
# OR use Fly.io for simpler deployment without K8s
```

---

## 📋 Quick Reference

### Docker Commands
```bash
# Build
docker build -t taxi-api:1.1.0 .

# Push
docker push username/taxi-api:1.1.0

# Run
docker run -p 8000:8000 taxi-api:1.1.0
```

### Kubernetes Commands
```bash
# Deploy
kubectl apply -f k8s/

# Update
kubectl set image deployment/taxi-prediction-api api=username/taxi-api:1.2.0 -n ml-prediction

# Rollback
kubectl rollout undo deployment/taxi-prediction-api -n ml-prediction

# Monitor
kubectl get all -n ml-prediction
kubectl logs -f deployment/taxi-prediction-api -n ml-prediction

# Delete
kubectl delete -f k8s/
```

### Complete Workflow
```bash
# 1. Train model
python src/train.py --data data/new.csv --version v1.2.0

# 2. Promote
python src/promote_model.py production --version v1.2.0

# 3. Build & push
docker build --build-arg MODEL_VERSION=v1.2.0 -t username/taxi-api:1.2.0 .
docker push username/taxi-api:1.2.0

# 4. Deploy
kubectl set image deployment/taxi-prediction-api api=username/taxi-api:1.2.0 -n ml-prediction

# 5. Verify
kubectl rollout status deployment/taxi-prediction-api -n ml-prediction
```

---

**Last Updated**: February 8, 2026  
**Version**: 2.0.0