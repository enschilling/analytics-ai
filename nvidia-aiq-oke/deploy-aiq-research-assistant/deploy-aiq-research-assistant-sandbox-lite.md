# Lab 3: Deploy and Test AI-Q

## Introduction

Deploy NVIDIA AI-Q 2.1.0 in FRAG (Foundational RAG) mode on Oracle Kubernetes
Engine (OKE), connect it to the RAG services from Lab 2, and generate a short
technical explanation with a public web citation for the Asterion review.
AI-Q adds an agent workflow that can choose
tools, search sources, and synthesize a response rather than only answer from
an uploaded document.

This lab demonstrates deployment, service connectivity, and short-answer web
research. AI-Q also supports longer, multi-step deep-research reports, but
report generation and export are outside this workshop's exercise scope.

### Objectives

- Create a namespace-scoped ConfigMap with the workshop's hosted-model settings.
- Deploy AI-Q on OKE and verify its connection to the RAG backend.
- Generate a short web-research answer and verify its citation.
- Explain which components run on OCI and which use NVIDIA-hosted APIs.

Estimated Time: 25 minutes. Deployment and hosted API response times can vary.

## Prerequisites

Complete Labs 1 and 2. RAG and its local models must be Ready. Keep the same
Cloud Shell session, namespace, kubeconfig, and credentials. The
`aiq-credentials` Secret from Lab 1 and `ngc-secret` from Lab 2 must exist.

Use only public workshop material. The portals use HTTP and are not intended
for confidential documents or sensitive questions. This lab does not require
additional GPUs or permission to change OCI networking or shared infrastructure.

## Task 1: Prepare the AI-Q model configuration

The original hosted model endpoints used by this version of AI-Q were no
longer available during workshop validation. The supplied configuration uses
`nvidia/nemotron-3.5-super-vl-120b-a12b`, which produced a short answer with an
Oracle web citation in the December 8, 2026 test. It preserves AI-Q's existing agent
aliases and RAG integration; it does not require rebuilding container images.

The ConfigMap stores application settings, not credentials. AI-Q continues to
read the NVIDIA and Tavily API keys from the Secret created in Lab 1.

1. Confirm that you can create and patch ConfigMaps in your assigned namespace:

    ```bash
    <copy>
    kubectl auth can-i create configmaps --namespace "$LAB_NAMESPACE"
    kubectl auth can-i patch configmaps --namespace "$LAB_NAMESPACE"
    </copy>
    ```

    Both commands must return `yes`. If either returns `no`, ask the facilitator
    to check your namespace role; do not switch to an administrator account.

2. Run the complete command block below **in Cloud Shell**. It creates an
   `aiq-workshop` directory in your Cloud Shell home folder, changes into that
   directory, and downloads two files there using `curl`:

    - `config_web_frag.yml` contains the workshop's AI-Q model and agent settings.
    - `aiq-workshop-values.yaml` tells Helm how to mount that configuration.

    You do not need to click links, download files to your computer, or upload
    them to Cloud Shell. Copy the entire block and run it once; the `-o` options
    save each download with the filename used by the following steps.

    <!-- PUBLICATION GATE: publish the revised config and values in this same
    change before releasing this guide. Checksums below reject the old hosted-model
    configuration. A facilitator preview can point AIQ_FILES_BASE at the published
    feature branch containing these exact assets; never silently use old files. -->

    ```bash
    <copy>
    (
    set -euo pipefail
    mkdir -p "$HOME/aiq-workshop"
    cd "$HOME/aiq-workshop"
    export AIQ_FILES_BASE="https://raw.githubusercontent.com/oracle-livelabs/analytics-ai/main/nvidia-aiq-oke/deploy-aiq-research-assistant/files/sandbox-lite"
    curl --fail --location --retry 2 --max-time 60 \
      "$AIQ_FILES_BASE/config_web_frag.yml" -o config_web_frag.yml
    curl --fail --location --retry 2 --max-time 60 \
      "$AIQ_FILES_BASE/aiq-workshop-values.yaml" -o aiq-workshop-values.yaml
    printf '%s  %s\n' 'f81f8bb8f0e88f4fd589db29ff104f549f39f0028566ee6a0b247ced80133566' config_web_frag.yml 'a5bcc3b079f5ccbea0affcbcc52f068c06fccb1f2e06859dcb178290e5c1b77d' aiq-workshop-values.yaml | sha256sum --check -
    )
    cd "$HOME/aiq-workshop"
    </copy>
    ```

    > **NOTE:** If you would like to view the files directly, open the
    > [workshop configuration](files/sandbox-lite/config_web_frag.yml) or
    > [Helm values file](files/sandbox-lite/aiq-workshop-values.yaml). These links
    > are for reference; the command block above downloads the files you need
    > into Cloud Shell.

    Both checksum checks must print `OK`. If a download or checksum fails, stop
    and ask the facilitator for the published files.
    Do not continue with an empty or older configuration.

3. Create the ConfigMap in your namespace. The same name is safe for every
   attendee because ConfigMaps are namespace-scoped.

    ```bash
    <copy>
    kubectl --namespace "$LAB_NAMESPACE" create configmap aiq-workshop-config \
      --from-file=config_web_frag.yml=config_web_frag.yml \
      --dry-run=client -o yaml |
    kubectl --namespace "$LAB_NAMESPACE" apply -f -
    </copy>
    ```

    Expected result: `configmap/aiq-workshop-config created` or `configured`.

## Task 2: Deploy AI-Q in FRAG mode

1. Install AI-Q into the same assigned namespace. `aiq.appname` must equal
   `$LAB_NAMESPACE`; otherwise the chart attempts to create another namespace.
   The values file mounts your ConfigMap into the backend while preserving the
   chart's PostgreSQL initializer volume.

    ```bash
    <copy>
    helm upgrade --install aiq210-frag \
      https://helm.ngc.nvidia.com/nvidia/blueprint/charts/aiq2-web-2.1.0.tgz \
      --namespace "$LAB_NAMESPACE" \
      --username '$oauthtoken' \
      --password "$NGC_API_KEY" \
      --reset-values \
      --values aiq-workshop-values.yaml \
      --set aiq.appname="$LAB_NAMESPACE" \
      --set aiq.project.deploymentTarget=kind \
      --set 'aiq.apps.backend.imagePullSecrets[0].name=ngc-secret' \
      --set 'aiq.apps.frontend.imagePullSecrets[0].name=ngc-secret' \
      --set-string aiq.apps.backend.env.CONFIG_FILE=configs/config_web_frag.yml \
      --set-string aiq.apps.backend.env.RAG_SERVER_URL=http://rag-server:8081/v1 \
      --set-string aiq.apps.backend.env.RAG_INGEST_URL=http://ingestor-server:8082/v1 \
      --set-string aiq.apps.backend.env.COLLECTION_NAME=aiq_frag_workshop \
      --set aiq.apps.postgres.image.repository=docker.io/bitnami/postgresql \
      --set aiq.apps.frontend.service.type=ClusterIP \
      --set aiq.apps.backend.ingress.enabled=false \
      --set aiq.apps.frontend.ingress.enabled=false \
      --set aiq.apps.postgres.ingress.enabled=false \
      --wait=false
    </copy>
    ```

2. Correct the PostgreSQL initializer image, restart the backend so it loads
   the ConfigMap even when you repeat the lab, and wait for readiness:

    AI-Q chart 2.1.0 renders the backend's database-wait initializer with an
    image reference separate from `aiq.apps.postgres.image.repository`. The
    database image setting above does not change that initializer. This patch
    changes the wait container's client image, not the database password or
    stored data. Repeat it after each Helm upgrade; the tested chart requires
    the patch even when the PostgreSQL server itself is healthy.

    ```bash
    <copy>
    kubectl --namespace "$LAB_NAMESPACE" patch deployment aiq-backend --type=json \
      -p='[{"op":"replace","path":"/spec/template/spec/initContainers/0/image","value":"docker.io/bitnami/postgresql:latest"}]'
    </copy>
    ```
    ```bash
    <copy>
    kubectl --namespace "$LAB_NAMESPACE" rollout restart deployment/aiq-backend
    </copy>
    ```
    ```bash
    <copy>
    kubectl --namespace "$LAB_NAMESPACE" rollout status deployment/aiq-postgres --timeout=20m
    </copy>
    ```
    ```bash
    <copy>
    kubectl --namespace "$LAB_NAMESPACE" rollout status deployment/aiq-backend --timeout=20m
    </copy>
    ```
    ```bash
    <copy>
    kubectl --namespace "$LAB_NAMESPACE" rollout status deployment/aiq-frontend --timeout=20m
    </copy>
    ```

3. Confirm the backend's mounted model settings without displaying credentials:

    ```bash
    <copy>
    kubectl --namespace "$LAB_NAMESPACE" exec deployment/aiq-backend -c backend -- \
      /app/.venv/bin/python -c 'from pathlib import Path; print("\n".join(line.strip() for line in Path("/app/configs/config_web_frag.yml").read_text().splitlines() if line.lstrip().startswith("model_name:")))'
    </copy>
    ```

    Use the backend's installed Python runtime; its container does not include
    `grep`. This command prints only model names, not credential settings.

    Expected result: three `model_name` entries, all using
    `nvidia/nemotron-3.5-super-vl-120b-a12b`. The internal alias names are retained for
    compatibility; they no longer identify the actual hosted models being called.

## Task 3: Check health and generate a cited short answer

1. In Cloud Shell, start a local port-forward. This does not create a public
   endpoint or load balancer:

    ```bash
    <copy>
    kubectl --namespace "$LAB_NAMESPACE" port-forward service/aiq-backend 8000:8000
    </copy>
    ```

    Leave it running. Open another Cloud Shell terminal and run:

    ```bash
    <copy>
    curl --fail --show-error --max-time 30 http://127.0.0.1:8000/health
    curl --fail --show-error --max-time 30 http://127.0.0.1:8000/v1/knowledge/health
    </copy>
    ```

    Expected results: `status` is `healthy` in both responses, and the knowledge
    response identifies `foundational_rag`. This confirms service connectivity,
    not a completed research request. Return to the port-forward terminal and
    press `Ctrl+C` when both checks pass.

2. Open `$AIQ_APP_URL` from the LiveLabs Resources tab. Confirm the Research
   Assistant loads. Open **Data Sources**, select **Connections**, and enable
   **Web Search**. Leave unrelated connections disabled.

3. Research the general engineering principle behind the investigation. Submit
   the following **short-answer** question; do not request a report or approve
   a research plan:

    ```text
    <copy>
    Search the web for CED Engineering's Engine Cooling and Lubrication Systems course M04-045. In two or three sentences, explain why restricted radiator airflow can cause overheating even when coolant circulates. Cite the source with its URL. Focus on heat transfer and do not infer a cause or readiness status for Asterion's cars.
    </copy>
    ```

    Click **Send message** after entering the question and confirm that your
    question appears in the conversation. If a new session opens but the text
    remains in the input box, it has not been submitted; click Send once after
    the session is ready. Do not submit another request while one is running.

    Expected result: a short explanation with a CED Engineering citation.
    This is supporting research, not evidence about the fictional cars. The
    Asterion PDFs are not public web sources. **Do not enable Knowledge Base
    or assume that AI-Q automatically uses the collection from Lab 2.**

4. Open the citation and read the relevant passage. The public
   [CED Engineering course](https://www.cedengineering.com/userfiles/M04-045%20-%20Engine%20Cooling%20and%20Lubrication%20Systems%20-%20US.pdf)
   discusses the radiator in section **1.2.1**, the fan and shroud in **1.2.4**,
   and radiator airflow obstructions in **1.5.5**. Use the section headings;
   PDF viewer page numbers include the front matter.

    Does the source support the heat-transfer explanation? Check the publisher,
    date, and applicability. Naming a reference makes the exercise more
    repeatable, but you must still verify that the link opens and supports the
    answer. An empty **References** section or an unavailable cited page does
    not pass this check; ask the facilitator rather than accepting the answer.
    General
   radiator guidance cannot prove Asterion's root cause, validate CS-017, or
   replace the EC-204 inspection records. Exact wording and sources can vary.

    If the request stalls for five minutes, fails, or produces a plan instead
    of a short answer, ask the facilitator for help. Do not approve a report or
    repeatedly resubmit. Hosted model availability and rate limits can affect
    answers even when Kubernetes pods are Ready.

    ![AI-Q completes the Asterion supporting research with Web Search and a CED Engineering citation](../shared-images/asterion-aiq-web-answer.png)

    <!-- December8 current-environment pilot passed this exact source-specific
    prompt. A fresh full deployment/copy-and-paste run, citation availability,
    group concurrency and representative-attendee timing remain separate checks. -->

## Task 4: Brief the engineering team

Use your Lab 2 notes and the public source you just reviewed to prepare a
three-part verbal brief:

- **Internal evidence:** which design qualifies under the prepared conditions,
  and which document supports the comparison?
- **Public context:** what general principle helps explain the investigation,
  and which public source supports it?
- **Open decision:** what inspection and approval evidence is still missing?

You are combining findings manually. The workshop does not implement an
automated cross-application handoff, persist an engineering decision as agent
memory, execute tests, or authorize a release. Treat an unsupported confident
answer as an error to investigate, not a readiness decision.

## Understand the value: Oracle + NVIDIA

This exercise combines Oracle's managed Kubernetes and GPU infrastructure with
NVIDIA's application blueprints, inference microservices, and research-agent
software. It illustrates the integration described in the
[Oracle + NVIDIA partnership](https://www.oracle.com/cloud/nvidia/).

| Component | Where it runs in this workshop | What it provides |
| --- | --- | --- |
| OKE, namespace controls, and persistent storage | OCI | A shared platform for deploying and operating the applications with scoped attendee access. |
| NVIDIA RAG and local NIM models | OKE on OCI, including two NVIDIA A100 GPUs | Document retrieval, local generation, and embeddings exercised in Lab 2. |
| AI-Q frontend, backend, and PostgreSQL | OKE on OCI | The research-assistant application and agent orchestration. |
| AI-Q model inference and web search | NVIDIA-hosted API and Tavily | Hosted reasoning and public-source search for the short answer in this lab. |

The value is not simply another chat screen: NVIDIA supplies reusable agent and
inference components, while OCI provides the platform on which you deploy,
connect, and operate them. This two-GPU profile uses hosted AI-Q inference to
avoid deploying an additional large research model locally. It does not mean
that all inference runs on OCI or that this sandbox is production-hardened.

Discuss how Lab 2's document-grounded answer differs from this web-research
answer. Which source supports each response, and what would you need to verify
before using it to make a business decision?

### Beyond this lab: deep research

AI-Q also supports longer workflows that plan research, gather evidence, and
produce citation-backed reports. This workshop does not ask you to generate or
export one: the replacement configuration passed the short-answer test, but
full report completion was not validated. A healthy deployment or cited short
answer should not be presented as a completed deep-research exercise.

Explore NVIDIA's [AI-Q 2.1.0 overview and architecture](https://github.com/NVIDIA-AI-Blueprints/aiq/tree/v2.1.0#overview)
and [asynchronous deep-research documentation](https://github.com/NVIDIA-AI-Blueprints/aiq/tree/v2.1.0#async-deep-research-jobs)
for further learning outside this timed workshop.

<!-- Before publication: publish revised files/sandbox-lite assets with this
guide and verify canonical downloads/checksums. December8 current-environment
pilot passed the three Asterion RAG questions and source-specific AI-Q prompt.
Still run the complete revised copy/paste deployment in a fresh reservation
and time a representative user. Group concurrency/full reports remain unvalidated. -->

## Conclusion

You deployed AI-Q on OKE using the workshop's model configuration, verified its
RAG service connection, and generated a short answer with a source you reviewed.
Together with Lab 2, you have separated controlled engineering evidence from
public technical context and identified why a recommendation is not a release. You have not generated or validated a deep-research report.

Continue to [Lab 4: Troubleshoot and Clean Up Workshop Resources](../validate-and-clean-up/validate-and-clean-up-sandbox-lite.md).

## Acknowledgements

- **Authors:** Oracle and NVIDIA workshop team
- **Last Updated:** December 2026
