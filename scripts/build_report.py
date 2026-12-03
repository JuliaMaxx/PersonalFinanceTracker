"""Generate an evidence-aware report. Requires reportlab."""
from pathlib import Path
import json
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output/pdf/lab-report.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)
EVIDENCE = ROOT / "evidence"
results_file = EVIDENCE / "results.json"
results = json.loads(results_file.read_text()) if results_file.exists() else {}
required_screenshots = ["terraform-init", "terraform-validate", "terraform-plan", "terraform-apply", "render-dashboard", "terraform-update", "terraform-destroy", "k8s-nodes", "k8s-healing", "k8s-events", "k8s-scaling", "k8s-endpoints", "k8s-traffic", "k8s-rollout"]
complete = (results.get("completed") is True
            and all(isinstance(results.get(k), str) and results[k].strip() for k in ("terraform", "healing", "scaling", "rollout"))
            and all((EVIDENCE / (name + ".png")).exists() for name in required_screenshots))
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Note", parent=styles["BodyText"], textColor=colors.HexColor("#475569"), spaceAfter=9, leading=12))
styles["Title"].textColor = colors.HexColor("#173858")
styles["BodyText"].leading = 12
styles["BodyText"].fontSize = 9.5
story = []
def text(value, style="BodyText"):
    story.append(Paragraph(escape(value), styles[style]))
    story.append(Spacer(1, 5))
def heading(value): text(value, "Heading2")
def observation(key):
    text("Recorded observation: " + str(results.get(key, "Not executed / no runtime evidence supplied.")), "Note")

text("Infrastructure as Code and Kubernetes", "Title")
text("PersonalFinanceTracker | Laboratory report | 3 December 2026", "Note")
text("STATUS: COMPLETED - RESULTS AND EVIDENCE RECORDED BY AUTHOR" if complete else "STATUS: IMPLEMENTATION PREPARED - LIVE EXPERIMENTS INCOMPLETE", "Heading2")
if complete:
    text("This lab uses the supplied Django PersonalFinanceTracker application in place of PizzaWSB. The author recorded the Terraform lifecycle and Kubernetes experiments below and supplied the screenshots in the appendix. A separate disposable Render stack was used for the lifecycle exercise; the previously existing GitHub-backed service was outside that stack.")
else:
    text("This report documents code prepared from the supplied Django repository. PersonalFinanceTracker is used in place of PizzaWSB. An existing Render service was reported by the user, but its availability was not verified and it was not changed. Cloud lifecycle and Kubernetes experiments remain incomplete until the author records actual results and supplies the evidence.")
heading("1. Terraform and Render")
text("The Render configuration defines PostgreSQL 16 and an image-backed Docker web service pulling from GHCR. Both resources share a region. The web service receives a private database URL and a sensitive Django key. API credentials are supplied through a private terraform.tfvars file; generated database credentials are not hard-coded. State and saved plans must remain private.")
text("The lifecycle procedure covers init, validate, plan, apply, an in-place LAB_VERSION environment update, and destroy. A separate disposable pft-lab stack avoids deleting the existing Render application. The original Docker provider module is preserved locally. Cloud provisioning uses account credentials and a published image reference.")
observation("terraform")
heading("2. Kubernetes deployment")
text("Manifests provide a dedicated namespace, a persistent PostgreSQL StatefulSet and headless Service, a one-off migration Job, a two-replica web Deployment and a ClusterIP Service. Secrets are created locally from an excluded env file. Readiness checks database connectivity; liveness checks the application process. Web responses expose pod hostname and lab version to support measurements.")
text("The same manifests target Killercoda or a local multi-node cluster. Persistent storage provisioning or a configured static volume and schedulable worker capacity are prerequisites. PostgreSQL has one replica: durable pod storage is not database high availability, and node-local volumes do not provide cross-node recovery.")
heading("3. Verification performed in this workspace")
text("The environment initially had no Terraform executable, no current kubectl context and no running Docker daemon. Terraform 1.14.0 init and provider-backed validate succeeded with Render provider 1.9.1. Django system checks, HCL/YAML parsing and Kustomize rendering also passed. Details are recorded in evidence/local-validation.txt. The appendix contains supplied screenshots and explicitly identifies any missing evidence.")
story.append(PageBreak())
text("Experiments and analytical conclusions", "Title")
heading("Self-healing")
text("Delete one web pod, then compare pod names/UIDs and inspect ReplicaSet creation, scheduler and startup events. A replacement with a new UID and restoration of the desired Ready replicas verifies reconciliation. A container crash normally produces a restart within the same pod, which is a separate mechanism.")
observation("healing")
heading("Horizontal scaling and load balancing")
text("Scale the web Deployment to three replicas. Match the three Ready pod IPs to Service EndpointSlice entries, then send 300 fresh HTTP connections through the in-cluster Service. Count response hostnames to demonstrate requests reaching multiple backends. Endpoint presence alone does not demonstrate traffic distribution; equal request counts are not required.")
observation("scaling")
heading("Rolling update and availability")
text("Change LAB_VERSION using kubectl set env while a separate client continuously samples readiness. Track rollout status and old/new ReplicaSets; responses should transition from v1 to v2 without failed requests. maxUnavailable=0 and maxSurge=1 retain ready capacity when resources are available. Rollout success alone is not proof of zero downtime; finite sampling establishes only that no failures were observed during the measurement interval.")
observation("rollout")
heading("Conclusions")
if complete:
    text("The recorded experiments can be assessed against the screenshots and measurements above. Terraform makes resource dependencies and lifecycle changes reviewable. Kubernetes restores the desired web replica count, supports distribution through a Service and coordinates readiness-based rolling replacement. Availability conclusions are limited to the recorded sampling window. The single PostgreSQL replica remains an availability bottleneck; scaling application pods does not provide database failover.")
else:
    text("Terraform makes resource dependencies reviewable, while Kubernetes reconciles workloads, scales service capacity and coordinates replacement pods. These remain expected properties until execution evidence is recorded. The single database remains an availability bottleneck, and application replicas do not remove it.")
heading("References and reproducibility")
for url in ["https://registry.terraform.io/providers/render-oss/render/1.9.1/docs", "https://kubernetes.io/docs/concepts/workloads/controllers/deployment/", "https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/"]:
    text(url, "Note")
text("LAB.md contains commands, prerequisites, interpretation criteria and cleanup. scripts/traffic.py records backend counts, versions and request failures. scripts/package_submission.py excludes private variables, state, secrets, caches and local databases.")
story.append(PageBreak())
text("Evidence appendix", "Title")
items = [("terraform-init", "Terraform initialization"), ("terraform-validate", "Terraform validation"), ("terraform-plan", "Terraform creation plan"), ("terraform-apply", "Terraform apply"), ("render-dashboard", "Render resources and health"), ("terraform-update", "In-place update"), ("terraform-destroy", "Terraform destruction"), ("k8s-nodes", "Multi-node cluster"), ("k8s-healing", "Replacement pod"), ("k8s-events", "Kubernetes events"), ("k8s-scaling", "Three web replicas"), ("k8s-endpoints", "Service EndpointSlices"), ("k8s-traffic", "Backend request distribution"), ("k8s-rollout", "Rolling update and continuous traffic")]
if (EVIDENCE / "local-cluster.png").exists():
    items.append(("local-cluster", "Local multi-node cluster verification"))
if results.get("local"):
    text("Local execution observation: " + str(results["local"]), "Note")
for name, label in items:
    path = EVIDENCE / (name + ".png")
    if path.exists():
        width, height = ImageReader(str(path)).getSize()
        scale = min(475 / width, 460 / height)
        story.append(KeepTogether([Paragraph(escape(label), styles["Heading2"]), Image(str(path), width=width*scale, height=height*scale), Spacer(1, 12)]))
    else:
        text(label + ": MISSING - capture during actual execution.", "Note")

def footer(canvas, doc):
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawString(48, 28, "PersonalFinanceTracker | Lab implementation and evidence status")
    canvas.drawRightString(547, 28, str(doc.page))
SimpleDocTemplate(str(OUT), pagesize=(595,842), rightMargin=48,leftMargin=48,topMargin=42,bottomMargin=48).build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
