# Terraform and Kubernetes lab - PersonalFinanceTracker

## Scope and status

The supplied repository is PersonalFinanceTracker (Django), not PizzaWSB. These files adapt the requested experiments to that source. The user approved using PersonalFinanceTracker. The earlier lab instructions referenced in the assignment were not supplied.

Prepared: 3 December 2026. Cloud apply/update/destroy and Kubernetes experiments have NOT been executed. The user has an existing Render deployment, but no Render credentials, published GHCR image reference, or active Kubernetes context were available to this session. The existing app must not be destroyed as part of this lab. Do not submit the PDF as proof of deployment until you add actual evidence.

## Your existing service and GHCR publishing

The user supplied https://personal-finance-tracker-k91v.onrender.com/finance_tracker/landing_page/ and confirmed the Render source is GitHub. The local Git remote is https://github.com/JuliaMaxx/PersonalFinanceTracker.git. The public page could not be fetched by the web tool in this session, so its availability was not verified.

A GitHub build does not provide a GHCR image automatically. Push these changes to your repository, open Actions > Publish lab image to GHCR > Run workflow, and wait for success. The workflow uses GitHub's built-in GITHUB_TOKEN; no personal token needs to be pasted into a file. Then open your GitHub profile > Packages > personalfinancetracker > Package settings and make it public if appropriate for the lab. Newly published packages may be private.

Expected image repository: `ghcr.io/juliamaxx/personalfinancetracker`. The workflow publishes `lab-v1` and an immutable `sha-COMMIT` tag printed in its summary. Prefer that commit tag in Terraform and Kustomize. Publication was not run in this session. Keep the existing Render service unchanged; use a separate lab stack for Terraform destroy.

## Build and publish the image

Run from this project directory with Docker running. Substitute your lowercase GitHub owner. Authenticate to GHCR using `docker login ghcr.io` with a token entered interactively (packages:write for publishing). Do not put tokens in commands or screenshots.

```bash
export IMAGE=ghcr.io/YOUR_LOWERCASE_OWNER/personal-finance-tracker
docker build -t "$IMAGE:lab-v1" personal_finance_tracker
docker push "$IMAGE:lab-v1"
```

Use a public image for the simplest lab setup. For private images, configure a Render GHCR registry credential and set `registry_credential_id`; on Kubernetes create a `ghcr-pull` docker-registry Secret and add `imagePullSecrets: [{name: ghcr-pull}]` to both web and migration pod specs. Never archive registry Secrets.

## Existing Render deployment

An existing Render app does not automatically belong to Terraform. Use a separate disposable lab service/database (the default `pft-lab` names) for the full create/destroy exercise. Do not import and destroy the existing app. If you choose to manage it instead, first back up the database, import each resource by its actual ID and review a plan until it preserves the existing configuration. Imported resources will also be destroyed by Terraform destroy, so they are unsuitable for a disposable lifecycle exercise without explicit intent.

To provide the image reference: open Render dashboard > your service > Settings and copy the image URL/tag if its source is a registry. If its source is GitHub/Dockerfile, Render builds it internally; publish the Dockerfile to GHCR using the commands above. A public app URL ending in onrender.com is not a container image reference.

For Killercoda, open https://killercoda.com/playgrounds and select a Kubernetes multi-node playground. Check the actual nodes and storage before proceeding; playground sessions are temporary. Keep the report evidence locally before the session expires.

## Part 1 - Render / Terraform

The Render provider is pinned to 1.9.1. The original Docker provider module is preserved under `terraform-local/`. Its previous build context has been corrected. Existing `terraform/terraform.tfvars` was left untouched, but it belongs to the old local configuration: back it up privately and replace it with values matching the example. Do not reuse local state against the new Render module. If an old state exists, first manage/clean up the original resources with their original configuration and state.

Terraform and Render are required. The defaults select PAID `starter` web and `basic_256mb` PostgreSQL resources; review current prices in your dashboard. Render generates the database password. Sensitive inputs are local variables; Terraform state and saved plans can still contain secrets in plaintext. Keep state/plan files private, and never include them in Moodle or screenshots.

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars locally: API key, owner ID, random Django key, image URL.
terraform init
terraform fmt -check
terraform validate
terraform plan -out=create.tfplan
terraform apply create.tfplan
terraform output web_url
```

Capture init, validate, plan, apply output and the Render dashboard showing both healthy resources. Open the web URL plus `/health/ready/`; the app is under `/finance_tracker/`. Render runs migrations as its pre-deploy command. The DB uses the same region and a private connection URL; public database access is disabled.

For an in-place update change `lab_version = "v2"` in terraform.tfvars, then:

```bash
terraform plan -out=update.tfplan
# Verify the web service shows ~ update in-place, with no replacement.
terraform apply update.tfplan
# Check /health/ready/ reports version v2 and the same service/database IDs.
terraform plan
# After collecting all evidence; this deletes the lab database and its data:
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

The last two commands execute Terraform's destroy lifecycle using a reviewed plan. If the assignment specifically requires the literal command, instead use `terraform destroy` and review/confirm its interactive plan. Capture destruction and the empty Render resource list. Only destroy these dedicated lab resources.

## Part 2 - Killercoda and local Kubernetes

Use a Killercoda multi-node Kubernetes playground. Upload/copy this project, or clone the updated repository. The shell commands below are Bash (Killercoda/WSL), not PowerShell. Use the same manifests with a local multi-node cluster; for example, with Docker running: `kind create cluster --name pft-lab --config k8s/kind.yaml.example`. Check your context before any mutation.

```bash
kubectl config current-context
kubectl get nodes -o wide
kubectl get storageclass
```

Require at least two Ready, schedulable nodes to demonstrate multi-node placement. The PVC needs a default dynamic StorageClass. Killercoda environments differ: if there is none, configure a provisioner appropriate to that lab before applying; a Pending PVC is not a successful deployment. Node-local storage survives pod restarts but does not make PostgreSQL resilient to node loss. PostgreSQL here has one replica, without database failover.

Edit `k8s/kustomization.yaml` to your published image. Keep the image tag immutable (or use a digest). Then:

```bash
cp k8s/secret.env.example k8s/secret.env
# Edit secret.env with unique strong passwords and a shared random Django key.
kubectl apply -f k8s/namespace.yaml
kubectl -n pft-lab create secret generic pft-secrets --from-env-file=k8s/secret.env
kubectl apply -k k8s
kubectl -n pft-lab rollout status statefulset/postgres --timeout=180s
kubectl -n pft-lab wait --for=condition=complete job/migrate --timeout=180s
kubectl -n pft-lab rollout status deployment/web --timeout=180s
kubectl -n pft-lab get pods -o wide
kubectl -n pft-lab logs job/migrate
```

The web readiness probe tests DB connectivity; the migration Job must also complete before testing the application. Re-run migrations for future schema changes using a new Job name after the prior job completes. Web pods do not run migrations concurrently. For external browser access use `kubectl -n pft-lab port-forward svc/web 8000:8000 --address 0.0.0.0` and the Killercoda port preview. Configure `DJANGO_CSRF_TRUSTED_ORIGINS` with the preview's exact HTTPS origin before testing forms. Locally bind the port-forward to 127.0.0.1. Port-forward is for browser access; use the Service from inside the cluster for load balancing experiments.

### Self-healing

```bash
mkdir -p evidence
kubectl -n pft-lab get pods -l app=web -o wide | tee evidence/healing-before.txt
POD=$(kubectl -n pft-lab get pod -l app=web -o jsonpath='{.items[0].metadata.name}')
kubectl -n pft-lab delete pod "$POD"
kubectl -n pft-lab rollout status deployment/web --timeout=180s
kubectl -n pft-lab get pods -l app=web -o wide | tee evidence/healing-after.txt
kubectl -n pft-lab get events --sort-by=.metadata.creationTimestamp | tee evidence/events.txt
```

Compare old and replacement pod names/UIDs and the Ready replica count. Inspect ReplicaSet `SuccessfulCreate`, scheduling and container startup events. Deletion proves controller replacement; a container process crash is a different mechanism, normally a kubelet restart in the SAME pod (higher restartCount). Do not delete the database for this experiment.

### Horizontal scaling and actual traffic distribution

```bash
kubectl -n pft-lab scale deployment/web --replicas=3
kubectl -n pft-lab rollout status deployment/web --timeout=180s
kubectl -n pft-lab get pods -l app=web -o wide | tee evidence/scaling.txt
kubectl -n pft-lab get endpointslices -l kubernetes.io/service-name=web -o yaml > evidence/endpointslices.yaml
kubectl -n pft-lab run traffic --image=python:3.12-alpine --restart=Never --command -- sleep 3600
kubectl -n pft-lab wait --for=condition=Ready pod/traffic --timeout=120s
kubectl -n pft-lab exec -i traffic -- python - < scripts/traffic.py | tee evidence/traffic.txt
```

The client makes 300 separate HTTP connections to `web:8000`. EndpointSlices must show three ready addresses matching web pod IPs; the output counts responses by hostname. More than one backend observed demonstrates distribution; exact equal counts are not required. Endpoint membership alone is not proof of traffic distribution. Check pod node names too; preferred spreading cannot guarantee placement when nodes have taints or insufficient capacity.

### Rolling update with continuous availability sampling

Leave `traffic` running. In terminal A:

```bash
kubectl -n pft-lab exec -i traffic -- python - < scripts/traffic.py | tee evidence/rollout-traffic.txt
```

Immediately in terminal B:

```bash
kubectl -n pft-lab set env deployment/web LAB_VERSION=v2
kubectl -n pft-lab rollout status deployment/web --timeout=180s
kubectl -n pft-lab rollout history deployment/web
kubectl -n pft-lab get rs,pods -o wide
kubectl -n pft-lab get events --sort-by=.metadata.creationTimestamp > evidence/rollout-events.txt
```

The log should contain v1 and v2 responses and zero request failures while old/new ReplicaSets overlap. `maxUnavailable: 0`, `maxSurge: 1`, readiness checks and graceful Gunicorn shutdown support availability when the cluster has capacity for a surge pod. A successful rollout alone does not establish zero downtime; finite sampling only establishes no observed outage at the sampling interval. `kubectl rollout undo deployment/web` provides rollback. An environment update demonstrates pod rollout, not a new binary release; a new image can be tested using `kubectl set image deployment/web web=IMAGE:NEW_TAG`.

For cleanup after saving evidence: `kubectl delete namespace pft-lab`. This deletes the dedicated namespace including its PVC; check your StorageClass reclaim policy before assuming underlying data is gone.

## Moodle deliverables and evidence

Run `python scripts/build_report.py` from this project directory after adding actual screenshots to `evidence/`. It generates `output/pdf/lab-report.pdf` and includes any of these images that exist: `terraform-init.png`, `terraform-validate.png`, `terraform-plan.png`, `terraform-apply.png`, `render-dashboard.png`, `terraform-update.png`, `terraform-destroy.png`, `k8s-nodes.png`, `k8s-healing.png`, `k8s-events.png`, `k8s-scaling.png`, `k8s-endpoints.png`, `k8s-traffic.png`, `k8s-rollout.png`. Redact API keys, tokens, database URLs/passwords and Secret manifests. In `evidence/results.json` record `terraform`, `healing`, `scaling`, `rollout` observations as strings; the report prints them as user-recorded observations. Empty evidence is explicitly marked incomplete.

Run `python scripts/package_submission.py` to rebuild `output/project-code.zip`. The archive includes application source, terraform/, k8s/, runbook and scripts. It excludes all .tfvars (including existing private values), state, plans, runtime secrets, Git data, virtual environments, databases and caches. Example variable files contain placeholders only. PDF is separate for Moodle.

## Official references

- https://registry.terraform.io/providers/render-oss/render/1.9.1/docs
- https://registry.terraform.io/providers/render-oss/render/1.9.1/docs/resources/postgres
- https://registry.terraform.io/providers/render-oss/render/1.9.1/docs/resources/web_service
- https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
- https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/
