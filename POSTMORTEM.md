# Post-Mortem Incident ShopOps — Pic de Charge CPU & Résilience EKS

- **Date :** 28 novembre 2026
- **Durée de l'incident :** ~4 minutes (test de charge simulé sur `ui.retail`)
- **Gravité :** SEV-2 (Dégradation potentielle de latence front-end sans indisponibilité)
- **Statut :** Résolu (Auto-scaling HPA + Remédiation Serverless validés)

## 1. Résumé Exécutif
Lors d'un pic de trafic HTTP simulé sur le microservice `ui` dans le namespace `retail`, l'utilisation CPU des pods a atteint **66 %** (au-dessus du seuil cible de 50 %). Le `HorizontalPodAutoscaler` (HPA) a automatiquement augmenté le nombre de réplicas de **2 à 5 pods**, maintenant la disponibilité du service à 100 %.

## 2. Chronologie (UTC)
- **T+00:00** : Activation de `metrics-server` et du HPA sur `deployment/ui` (`min=2`, `max=5`, cible CPU `50%`).
- **T+01:00** : Injection de charge HTTP via 3 réplicas `load-generator` vers `http://ui.retail.svc.cluster.local`.
- **T+02:30** : Charge CPU mesurée à `66%/50%` ; déclenchement du scale-out automatique vers **5 réplicas `ui`**.
- **T+04:00** : Arrêt du générateur de charge, validation d'un `rolling update` (`RELEASE_TEST=v2`) puis `rollout undo` vers la révision stable sans interruption.

## 3. Cause Racine & Détection
- **Cause racine :** Afflux soudain de requêtes HTTP simultanées saturant la capacité CPU initiale de 2 pods `ui`.
- **Détection & Remédiation :**
  - Niveau applicatif : `metrics-server` + HPA Kubernetes (`retail`).
  - Niveau infrastructure : Alarme CloudWatch `ShopOps-EKS-High-CPU` (`> 75%`) → SNS `shopops-eks-alerts` → Lambda `shopops-alert-handler` (`LabRole`) → archivage DynamoDB (`shopops-incidents`) et S3 (`shopops-alerts-archive-590183664539`).

## 4. Actions Préventives
1. Conserver les bornes HPA (`min=2`, `max=5`) et les `resources.requests/limits` sur tous les microservices critiques.
2. Maintenir la règle Prometheus `shopops-crashloop-alert` et l'archivage automatique des incidents dans DynamoDB/S3.
3. Exécuter systématiquement le script de nettoyage FinOps (`kubectl delete svc/pvc` + `terraform destroy`) en fin de session Lab.
