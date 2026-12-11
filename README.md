![Banner](./docs/images/banner.png)

# 🛒 ShopOps — Plateforme E-Commerce Cloud-Native DevSecOps & FinOps sur AWS

[![AWS](https://img.shields.io/badge/AWS-EKS%20v1.33-FF9900?style=flat-square&logo=amazon-aws&logoColor=white)](https://aws.amazon.com/eks/)
[![Terraform](https://img.shields.io/badge/IaC-Terraform-7B42BC?style=flat-square&logo=terraform&logoColor=white)](https://www.terraform.io/)
[![Jenkins](https://img.shields.io/badge/CI%2FCD-Jenkins-D24939?style=flat-square&logo=jenkins&logoColor=white)](https://www.jenkins.io/)
[![Trivy](https://img.shields.io/badge/DevSecOps-Trivy-1904DA?style=flat-square&logo=aquasecurity&logoColor=white)](https://github.com/aquasecurity/trivy)
[![Prometheus](https://img.shields.io/badge/Observability-Prometheus%20%26%20Grafana-E6522C?style=flat-square&logo=prometheus&logoColor=white)](https://prometheus.io/)
[![FinOps](https://img.shields.io/badge/FinOps-6.93%24%20%2F%2010%24-2EA44F?style=flat-square)]()

> 🎓 **Projet DevSecOps & Cloud FinOps** — Encadré par **Pr. Meriem Belguidoum**  
> 👥 **Réalisé par le trinôme :** **[Allali Bassent Takoua Allah , Touabi Maya Cherine, Zitouni Abderrahmane]**  
> 🎥 **Vidéo de démonstration :** [Regarder la démonstration complète sur Google Drive](https://drive.google.com/file/d/1cy9_r28u8ZvZjfQXqZtajSaNDxjWNR2Y/view?usp=drive_link)  
> 📄 **Analyse des incidents :** Consulter le fichier [`POSTMORTEM.md`](./POSTMORTEM.md)

**ShopOps** est un projet d'ingénierie Cloud et DevSecOps complet basé sur l'application distribuée *AWS Retail Store Sample App* (5 microservices). L'objectif est de déployer, automatiser, sécuriser et superviser cette boutique e-commerce sur **Amazon EKS**, tout en respectant les contraintes strictes d'un environnement **AWS Academy Learner Lab** (zéro clé IAM statique, budget FinOps plafonné à **10 $**).

---

## 📂 Où trouver notre travail dans ce dépôt ?

Ce dépôt est un fork de *AWS Retail Store Sample App* enrichi avec notre infrastructure et nos pipelines automatisés :
* **`terraform/`** : Provisionnement complet (VPC sans NAT Gateway, EKS v1.33, ECR, DynamoDB, S3, CloudWatch, Lambda).
* **`Jenkinsfile`** : Pipeline CI/CD automatisé (Build Docker → Scan Trivy → Push ECR → Rolling Update EKS).
* **`k8s/`** : Déploiement des 5 microservices, configuration HPA (`2-5` pods) et règles d'alertes Prometheus.
* **`grafana/`** : Export JSON de notre dashboard de supervision personnalisé.
* **`lambda/`** : Script Python de remédiation et d'archivage des alertes CloudWatch vers DynamoDB et S3.
* **`POSTMORTEM.md` & `cleanup.sh`** : Bilan des incidents résolus et script de nettoyage FinOps.

---

## 🖥️ Aperçu de l'Application E-Commerce

![Screenshot](./docs/images/screenshot.png)

### Microservices Déployés (Namespace `retail`)

| Microservice | Langage | Rôle & Persistance dans ShopOps |
| :--- | :--- | :--- |
| **[UI](./src/ui/)** | Java | Interface web storefront exposée via AWS Classic Load Balancer (HPA : 2 à 5 pods) |
| **[Catalog](./src/catalog/)** | Go | API de gestion du catalogue de produits |
| **[Cart](./src/cart/)** | Java | API de gestion des paniers clients connectée à **Amazon DynamoDB** (`shopops-carts`) |
| **[Orders](./src/orders/)** | Java | API de traitement et historique des commandes |
| **[Checkout](./src/checkout/)** | Node.js | Orchestration du tunnel de paiement et validation de commande |

---

## 🏗️ Architecture Cloud, DevSecOps & FinOps

L'infrastructure repose sur une topologie multi-AZ (`us-east-1a` et `us-east-1b`) entièrement provisionnée via **Terraform** :

                        [ Utilisateurs / Trafic HTTP ]
                                      │
                             [ AWS Load Balancer ]
                                      │
┌─────────────────────────────────────▼─────────────────────────────────────┐
│                        Amazon EKS Cluster (v1.33)                         │
│                                                                           │
│  ┌─────────────────────────── Namespace: retail ───────────────────────┐  │
│  │  [ ui (HPA: 2-5 pods) ] ──► [ catalog ]  [ checkout ]  [ orders ]   │  │
│  │           │                                                         │  │
│  │           └──► [ cart-carts ] ──────────► (Amazon DynamoDB)         │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                           │
│  ┌───────────────────────── Namespace: monitoring ─────────────────────┐  │
│  │  [ Prometheus ] ──► (Volume EBS gp3 10 Go)   [ Grafana ] [ Alertmgr ] │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────┬─────────────────────────────────────┘
                                      │
          ┌───────────────────────────┴───────────────────────────┐
          ▼                                                       ▼
[ Pipeline CI/CD & DevSecOps ]                         [ Remédiation Serverless ]
 GitHub ─► Jenkins ─► Trivy ─► ECR ─► EKS               CloudWatch ─► SNS ─► Lambda
                                                                         ├──► DynamoDB
                                                                         └──► S3 Archive

### Décisions Clés d'Architecture
* **Optimisation Réseau FinOps :** Utilisation de deux sous-réseaux publics routés vers une *Internet Gateway* gratuite afin d'éviter le coût fixe d'une NAT Gateway (~35 $/mois), ramenant le coût réel total de l'infrastructure à **6,93 $** (sur un budget de 10 $).
* **Gouvernance IAM Zero-Secret :** Authentification sans aucune clé d'accès statique grâce à l'utilisation exclusive du rôle préexistant **`LabRole`** (`LabInstanceProfile`) sur le cluster EKS, les nœuds EC2, le serveur Jenkins et la fonction Lambda.

---

## 🛠️ Stack Technique

| Domaine | Outils & Services AWS |
| :--- | :--- |
| **Cloud & Orchestration** | Amazon EKS (v1.33), EC2 (`t3.medium` workers, `t3.small` Jenkins), VPC Multi-AZ, Classic Load Balancer |
| **Infrastructure as Code** | Terraform (Remote Backend chiffré sur **Amazon S3** + State Locking sur **DynamoDB**) |
| **CI/CD & DevSecOps** | GitHub, Jenkins (`Jenkinsfile` déclaratif), Docker multi-stage, **Trivy** (`HIGH`/`CRITICAL`), **Amazon ECR** |
| **Observabilité & Stockage** | Helm (`kube-prometheus-stack`), Prometheus, Grafana, Alertmanager, **Amazon EBS CSI (`gp3`, 10 Go)** |
| **Remédiation Serverless** | Amazon CloudWatch Alarms (`CPU > 75%`), Amazon SNS, **AWS Lambda (Python 3.11)**, DynamoDB, S3 |

---

## 🚀 Guide de Déploiement Rapide

### 1. Provisionnement de l'Infrastructure (Terraform)
* `cd terraform/`
* `terraform init`
* `terraform plan`
* `terraform apply -auto-approve`

### 2. Connexion au Cluster EKS & Déploiement Applicatif
* `aws eks update-kubeconfig --region us-east-1 --name eks-shopops`
* `kubectl apply -f k8s/`

### 3. Validation de l'Autoscaling (HPA)
* `kubectl run load-generator --image=busybox:1.28 --restart=Never -n retail -- /bin/sh -c "while sleep 0.01; do wget -q -O- http://ui; done"`
* `kubectl get hpa -n retail -w`

### 4. Déploiement de la Stack d'Observabilité (Helm)
* `helm repo add prometheus-community https://prometheus-community.github.io/helm-charts`
* `helm repo update`
* `helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring --create-namespace`

---

## 🔄 Pipeline CI/CD & DevSecOps (`Jenkinsfile`)

À chaque `git push` sur la branche principale, Jenkins déclenche automatiquement 4 étapes :
1. **Build Docker :** Construction de l'image légère de l'interface `ui` (`retail-ui:${BUILD_NUMBER}`).
2. **Security Scan (Trivy) :** Analyse statique de l'image Docker pour détecter les vulnérabilités `HIGH` et `CRITICAL`.
3. **Push Amazon ECR :** Authentification via `LabRole` et envoi de l'image validée vers ECR.
4. **Rolling Update EKS :** Mise à jour sans coupure de service (`kubectl set image` + `kubectl rollout status`).

---

## 🛡️ Incidents Résolus (Résumé)

1. **Stockage Persistant EBS (`InvalidIdentityToken`) :** Blocage du volume Prometheus de 10 Go en statut `Pending` dû à la restriction OIDC/IRSA d'AWS Learner Lab. Résolu en s'appuyant sur le rôle d'instance des nœuds (`LabRole`) et en redémarrant `ebs-csi-controller`.
2. **Persistance Lambda vers DynamoDB (`ValidationException`) :** Échec d'insertion des alertes CloudWatch résolu par l'ajout explicite de la clé primaire `"id"` dans le schéma de données Python (`lambda/lambda_function.py`).

---

## 🧹 Nettoyage FinOps (`Teardown`)

* `chmod +x cleanup.sh`
* `./cleanup.sh`
