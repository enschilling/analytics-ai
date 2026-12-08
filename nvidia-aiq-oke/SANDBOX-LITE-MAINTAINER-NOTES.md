# Sandbox-lite: Asterion Racing author and facilitator notes

## Scope and evidence

This revision changes only the two-GPU attendee path and its supporting assets.
The seven-GPU and Tenancy lab instructions are unchanged. It reuses the
Asterion Racing scenario from the November 30 AIEL workshop-leads handoff.
The shared planning scenario is fictional; additional identifiers, dates,
temperatures, conditions and wording here are workshop fixtures, not measured
engineering results or a newly approved shared-event dataset.

The shared scenario establishes overheating, restricted airflow as a likely
contributor, A failing the simulated cooling requirement, B and C qualifying,
and added masses of 0.4 kg and 1.1 kg. Design B requires a revised mounting
bracket, mounting inspection and leak test. Preserve these facts if editing
the packet. Coordinate fixture changes with other AIEL workshop owners.

The packet deliberately uses snapshot S1, before kit inspections. The keynote's
later delivered-kit snapshot must not be substituted for S1 release evidence.
The PDF's dates describe the fictional snapshot, not the date of a live test.

## Validated fixes incorporated

December 8, 2026, in one attendee namespace on shared OKE:

- One current NGC key passed authenticated artifact download and hosted inference.
- Helm 3.19.0 installed in Cloud Shell; the workflow uses RAG chart 2.6.0
  recovered from immutable NVIDIA source commit
  `9aa70127e7ce69528244a79f4a7b97c484739cb3` with its six locked dependencies.
  The published blueprint package URL returned HTTP 404.
- Ingestor and model-cache placement patches allowed the existing GPU taint.
  SeaweedFS image and no-surge rollouts were retained. Two local NIMs became
  Ready and consumed exactly two GPUs.
- Hosted `nvidia/nemotron-3.5-rerank-1b` replaced the retired VL endpoint.
  RAG 2.6.0 required a one-line client-selection code patch, mounted through
  `workshop-reranker-compat`. Actual RAG query logs confirmed ten reranked
  passages in 300.35 ms. This is maintained application code, not just a value
  change or an NVIDIA-supported image update. Review it on any image change.
- AI-Q 2.1.0 used `nvidia/nemotron-3.5-super-vl-120b-a12b` in exactly three
  hosted-model entries. Agent aliases, thinking/token settings, Secret wiring
  and FRAG configuration were preserved. No bounded-setting change was needed.
- Both HTTP portals rendered; one PDF ingestion/RAG question and an AI-Q
  short answer with a reviewed Oracle citation passed. That test used the OCI
  Supercluster PDF/question, not the newly authored Asterion exercises.

The guide now includes the tested fixes. A complete fresh copy/paste run of
the revised guide remains required. RAG's new inline patch helper adds an
idempotent original-module checksum guard around the same validated change;
it must also be exercised in the fresh-reservation run.

### Asterion functional pilot, December 8

In the existing attendee namespace `aiq-261785`, all three new PDFs ingested
successfully (Uploaded3/3). All three Lab2 prompts completed with the expected
main findings. The source drawer returned the matching documents and revisions;
expanded extraction text included the comparison values, BR-B2, both required
checks and the missing-evidence boundary. Backend logs confirmed three reranked
documents for every query, taking285.63ms,231.16ms and202.77ms respectively.

The initial unrestricted AI-Q research completed, but added imprecise fault
examples. A tighter variation cited a site that returned HTTP521. Supplying
the exact reference URL in another variation yielded an empty References
section. Do not present those attempts as citation-validation passes.

The final guide prompt searches by the CED course title/number without embedding
its URL. In a new AI-Q session, only WebSearch enabled, it returned three
sentences and a working CEDPDF citation. The cited radiator, airflow-obstruction
and fan-shroud content supports the answer. No model/config/Deployment change
was needed. This is one successful functional pilot, not a guarantee of future
source availability or model response quality. Attendees must inspect citations.

The environment already contained the validated deployment; this pilot did not
rerun the updated chart packaging, inline compatibility helper, canonical asset
downloads, or complete Lab1 credential path. Publication/fresh-deployment,
timing and concurrency gates remain open. Evidence is retained in the validation
workspace under `artifacts/ll261785/asterion/`.

## New engineering packet and answer key

Download assets are in `deploy-rag-blueprint/files/asterion/`:

| File | Identity | Required interpretation |
| --- | --- | --- |
| `asterion-incident-report.pdf` | AR-IR-017 revision B | AR-01/AR-02 peak113/112 degrees Celsius exceed110; restricted airflow is suspected, not a proven root cause. |
| `asterion-simulation-comparison.pdf` | AR-SIM-042 revision A | CS-017: A112degC fails; B108degC,0.4kg and C107degC,1.1kg qualify. Prefer B for sourcing,0.7kg lighter. Prepared simulation only. |
| `asterion-ec204-test-plan.pdf` | EC-204 revision C | B.2 requires BR-B2, mounting inspection and leak test. No accepted kit results, release, installation or final track checks are supplied. Readiness unverified; missing is not failed. |

All three are one-page, text-based PDFs. The comparison also states its
interpretation in prose so the CPU extraction profile does not rely on table
recognition. The ZIP contains exactly these three PDFs. Do not ingest the
maintainer notes, answer key, JSON or ZIP as extra sources.

Edit `engineering-source.json`, then run `build_documents.py` with Python,
ReportLab and pypdf to regenerate the PDFs, ZIP and SHA256 document index.
The builder reads the adjacent source JSON. Render and inspect every page
after a content change. Keep document IDs, revisions, conditions and expected
answers aligned with both labs and the shared AIEL evidence.

The new AI-Q exercise asks for general public information about restricted
radiator airflow. It does not pass fictional evidence to Web Search or claim
AI-Q has automatically searched the RAG collection. Attendees manually compare
the findings. Do not imply a shared collection, persistent agent memory,
simulation execution, release authority or Oracle Database retrieval.

## Publication and pilot gates

1. Publish the revised Markdown, manifest, engineering PDFs/ZIP, AI-Q config
   and values together. No commit, push, merge or deployment is implied by a
   local edit. Lab 3 now uses the canonical upstream raw-file URL, with SHA256
   checks; the old upstream file is expected to fail until this revision is
   published. For a preview, publish a reviewed feature-branch commit and
   substitute its raw-file base. Do not remove the checksum or use old assets.
2. Verify both canonical AI-Q downloads against the hashes in Lab 3. Config
   line endings must remain LF, matching the checked-in `.gitattributes` rule.
   Update the documented hash whenever that asset is intentionally edited.
3. Run a fresh attendee reservation: copy every block, validate Helm client,
   package dependencies, apply all post-install patches, inspect mounted AI-Q
   model names and verify both health endpoints. Never regenerate an existing
   PostgreSQL password just to reconnect a shell.
4. Repeat the passed functional pilot in that fresh reservation: ingest exactly
   three PDFs into `asterion_engineering`, wait for Uploaded3/3,
   and ask all three RAG prompts. Verify sources and the evidence-gap behavior.
   Confirm hosted reranking in backend logs, not only answer generation.
5. Repeat the source-specific AI-Q short-answer prompt using only Web Search. Check that the
   public source supports the explanation and does not assert fictional-car
   readiness. Record completion time; no deep-research report is required.
6. Time a representative attendee and later test group concurrency. A single
   namespace pass does not establish GPU scheduling, hosted rate-limit or
   resource behavior for an event cohort.

## Screenshot follow-up

The Lab1 resource-values animation is retained. Three actual pilot screenshots
are included: Asterion's three-file collection form, expanded EC-204 source,
and completed AI-Q answer with WebSearch and its CED citation. Remaining useful
captures are a focused Completed/Uploaded3/3 view, Design B answer with cited
comparison, both NIMs Ready and the public reference opened to its relevant
section. Old OCI collection screenshots are not shown as Asterion evidence.
Use `shared-images/`, crop
application content, remove participant identifiers/secrets and keep each
image within1180x1180. Do not claim unrecorded screenshots were captured.

## Boundaries

Full AI-Q report generation/export, automatic cross-app knowledge handoff,
group concurrency, seven-GPU deployment and startup on future GPU nodes are
not established by this content revision. The two-GPU lab creates no OCI
network, load-balancer, DNS or cluster-level resources. No Terraform change
is required for the story or the namespace ConfigMaps described here.
