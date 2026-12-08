# Workshop Details

## Short Description

Deploy NVIDIA RAG and AI-Q from OCI Cloud Shell in one attendee namespace
on a shared Oracle Kubernetes Engine GPU cluster.

## Workshop Variants

| Entry point | GPU allocation | Application profile |
| --- | ---: | --- |
| `workshops/sandbox-lite/index.html` | 2 | RAG 2.6.0 with local Nemotron 3.5 Lightning generation and embedding NIMs; NVIDIA API reranking; AI-Q 2.1.0 FRAG. |
| `workshops/sandbox/index.html` | 7 | RAG 2.2.0 with local generation, embedding, reranking and page-elements models; AI-Q 2.1.0 FRAG. |

The two-GPU variant is the default deployment path. It follows the fictional
Asterion Racing engineering review: deploy the workspace, retrieve controlled
engineering evidence, research a general technical principle, and identify
missing release evidence. Plan approximately 100 minutes for lite, including
model startup; new story timing requires a representative-user pilot. The
seven-GPU variant remains a separate path with its previous timing estimate.

Only `sandbox-lite`, `sandbox`, and `tenancy` remain under `workshops/`.
Each variant contains only `index.html` and `manifest.json`. The removed
compatibility entry points must be replaced in any published workshop links.
The separate `tenancy` manifest retains the older bundle-based workflow.

### Content layout

Both Sandbox manifests follow Introduction, shared Get Started, Labs 1–4,
and shared Need Help. Lab 1 prepares the environment, Lab 2 deploys/tests
RAG, Lab 3 deploys/tests AI-Q, and Lab 4 troubleshoots and cleans up. The
two-GPU Lab 3 uses a cited short web answer and a manual engineering brief.
Deep-research report generation and export are outside the attendee exercise.

Markdown lives in the root-level `introduction`, `prepare-environment`,
`deploy-rag-blueprint`, `deploy-aiq-research-assistant`, and
`validate-and-clean-up` folders. The `-sandbox-lite.md` and `-sandbox.md`
suffixes distinguish commands and model profiles without duplicating the
HTML launcher. Reused screenshots live in root-level `shared-images/`.
The existing unsuffixed files still serve the legacy Tenancy workflow.

## Long Description

Attendees use their LiveLabs identity to download kubeconfig for a shared OKE
cluster, configure API credentials, and install RAG and AI-Q charts into one
assigned namespace. The platform provisions namespace RBAC, GPU/workload
quotas, the kubeconfig IAM policy, and two deterministic HTTP nip.io routes.

RAG and AI-Q keep their frontend Services internal as ClusterIP. Both portal
URLs use the existing shared Istio Gateway and load balancer; attendees need
no OCI network, DNS, ingress, or load-balancer administration rights.

The lite profile uses two local GPUs, CPU PDF text extraction, NVIDIA API
reranking, and NVIDIA API model calls for AI-Q research. It is not an API-only
RAG deployment. The seven-GPU profile keeps additional RAG model workloads
local and requires a separately admitted seven-GPU reservation.

## Prerequisites

- OCI Cloud Shell and the supplied namespace, OKE cluster/region, kubeconfig
  setup commands, and two HTTP application URLs.
- Available GPU capacity and enough CPU, memory and storage on the shared
  cluster; a namespace quota alone does not reserve hardware.
- Platform-installed operators, storage, Istio HTTP Gateway and public ingress.
- NGC model/chart entitlement, NVIDIA API access and a Tavily API key.
- Helm 3; the tested RAG chart failed with Helm 4.
- A text-based PDF for the lite document workflow.

AI-Q deploys PostgreSQL within the attendee namespace. The guide generates
its password securely and stores application credentials in a Kubernetes
Secret. RAG Helm creates and owns its registry and NGC Secrets.

## Validation Status and Image Follow-up

December 8, 2026: one attendee namespace passed two-GPU deployment, both HTTP
portals, PDF ingestion, document-grounded RAG and a cited AI-Q short answer.
The latest NGC key worked for both artifact download and hosted inference.
RAG used the exact2.6.0 source package with locked dependencies, hosted
`nvidia/nemotron-3.5-rerank-1b` and a one-line ConfigMap-mounted client patch;
AI-Q used `nvidia/nemotron-3.5-super-vl-120b-a12b`. RAG logs confirmed ten
reranked passages for the tested question. Two local NIMs were Ready, GPUquota2/2.

An additional December8 current-environment pilot ingested all three Asterion
PDFs and passed the three engineering questions, with source review and hosted
reranking confirmed. The final AI-Q exercise uses a source-specific CEDcourse
search; its short answer and working citation passed. The complete revised
deployment/copy-paste sequence and canonical downloads still need a fresh
end-to-end test after publication. See `SANDBOX-LITE-MAINTAINER-NOTES.md` for
the answer key, prompt refinements and remaining gates. Group concurrency,
full deep-research reports and the seven-GPU variant remain outside this pass.

Terraform in `terraform/nvida-gpu` now defaults to two GPUs. A seven-GPU
environment must explicitly set `gpu_quota=7` and reserve sufficient
capacity before launch.

## Screenshot Capture Checklist

For sandbox-lite, preserve the existing Lab1 resource-values animation.
Capture the Asterion three-file collection form, completed ingestion, DesignB
answer with source passages, EC-204 missing-evidence answer, AI-Q WebSearch
selection and completed technical short answer with its citation. Older OCI
collection screenshots are omitted from the new exercises because their labels
and results differ. Never present an old screenshot as new scenario evidence.

For the seven-GPU test, also capture model readiness showing all four local
NIM roles. The two-GPU images must show the two-local-model profile rather
than the seven-GPU deployment. Keep fresh screenshots in `shared-images/`
and within 1180 pixels on either dimension.

## Acknowledgements

- **Authors:** Oracle and NVIDIA workshop team
- **Last Updated:** December 2026
