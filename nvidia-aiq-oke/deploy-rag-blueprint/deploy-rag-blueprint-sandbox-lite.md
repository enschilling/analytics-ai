# Lab 2: Deploy and Test RAG

## Introduction

Asterion's engineers need an evidence-backed cooling recommendation. Deploy
the two-GPU RAG profile, ingest their fictional engineering records, and ask
questions that require the right document rather than general model knowledge.
The platform-owned HTTP route exposes your application without attendee
network administration.

### Objectives

- Install RAG and wait for the local model services.
- Ingest the three engineering PDFs and compare designs using source passages.
- Distinguish simulation evidence, inspection requirements, and completed results.

Estimated Time: 50 minutes, including model startup.

## Prerequisites

Complete Lab 1 in this variant. Keep its Cloud Shell session and exported variables available.

## Task 1: Deploy RAG Blueprint 2.6.0

1. Confirm that Cloud Shell uses Helm 3. RAG 2.6.0 failed validation with Helm
   4 because the rendered deployment contained a duplicate environment variable.

    ```bash
    <copy>
    helm version --short
    </copy>
    ```

    Continue only when the reported client major version is `v3`.

2. Prepare the exact RAG 2.6.0 chart used in validation. The packaged blueprint
   URL returned 404, so this command downloads NVIDIA's immutable release
   source and packages it with the six dependency versions from its lock file.
   It does not switch to another RAG release. NV-Ingest download uses your NGC
   key; public chart dependencies use their own official repositories.

    ```bash
    <copy>
    (
    set -euo pipefail
    mkdir -p "$HOME/workshop-charts"
    curl --fail --location --retry 2 --max-time 120 \
      https://codeload.github.com/NVIDIA-AI-Blueprints/rag/tar.gz/9aa70127e7ce69528244a79f4a7b97c484739cb3 \
      -o "$HOME/workshop-charts/rag-source.tar.gz"
    tar -xzf "$HOME/workshop-charts/rag-source.tar.gz" -C "$HOME/workshop-charts" --strip-components=3 \
      rag-9aa70127e7ce69528244a79f4a7b97c484739cb3/deploy/helm/nvidia-blueprint-rag
    helm repo add seaweedfs https://seaweedfs.github.io/seaweedfs/helm --force-update
    helm repo add elastic https://helm.elastic.co --force-update
    helm repo add zipkin https://zipkin.io/zipkin-helm --force-update
    helm repo add open-telemetry https://open-telemetry.github.io/opentelemetry-helm-charts --force-update
    helm repo add prometheus-community https://prometheus-community.github.io/helm-charts --force-update
    mkdir -p "$HOME/workshop-charts/nvidia-blueprint-rag/charts"
    helm pull https://helm.ngc.nvidia.com/nvidia/nemo-microservices/charts/nv-ingest-26.3.0.tgz \
      --username '$oauthtoken' --password "$NGC_API_KEY" \
      --destination "$HOME/workshop-charts/nvidia-blueprint-rag/charts"
    helm pull seaweedfs/seaweedfs --version 4.21.0 --destination "$HOME/workshop-charts/nvidia-blueprint-rag/charts"
    helm pull elastic/eck-elasticsearch --version 0.18.0 --destination "$HOME/workshop-charts/nvidia-blueprint-rag/charts"
    helm pull zipkin/zipkin --version 0.4.0 --destination "$HOME/workshop-charts/nvidia-blueprint-rag/charts"
    helm pull open-telemetry/opentelemetry-collector --version 0.130.2 --destination "$HOME/workshop-charts/nvidia-blueprint-rag/charts"
    helm pull prometheus-community/kube-prometheus-stack --version 76.3.0 --destination "$HOME/workshop-charts/nvidia-blueprint-rag/charts"
    helm dependency list "$HOME/workshop-charts/nvidia-blueprint-rag"
    helm package "$HOME/workshop-charts/nvidia-blueprint-rag" --destination "$HOME/workshop-charts"
    printf '%s\n' 'RAG_CHART_READY'
    )
    </copy>
    ```

    Expected result: all six dependencies show `ok`, Helm saves
    `nvidia-blueprint-rag-v2.6.0.tgz`, and the block prints `RAG_CHART_READY`.
    Stop if a download or packaging command fails; do not deploy an error page
    saved with a `.tgz` extension.

3. Deploy RAG into the assigned namespace. The command deliberately keeps the
   frontend internal (`ClusterIP`) because its public URL is platform-managed.

    ```bash
    <copy>
    helm upgrade --install rag \
      "$HOME/workshop-charts/nvidia-blueprint-rag-v2.6.0.tgz" \
      --namespace "$LAB_NAMESPACE" \
      --username '$oauthtoken' \
      --password "$NGC_API_KEY" \
      --reset-values \
      --set-string imagePullSecret.password="$NGC_API_KEY",ngcApiSecret.password="$NGC_API_KEY" \
      --set frontend.service.type=ClusterIP \
      --set-string seaweedfs.image.repository=docker.io/chrislusf/seaweedfs \
      --set server.workers=4,nv-ingest.redis.replica.replicaCount=0 \
      --set nv-ingest.resources.limits.cpu=24,nv-ingest.resources.limits.memory=24Gi \
      --set nimOperator.nim-llm.enabled=true \
      --set-json 'nimOperator.nim-llm.tolerations=[{"key":"nvidia.com/gpu","operator":"Equal","value":"present","effect":"NoSchedule"}]' \
      --set nimOperator.nim-llm.image.repository=nvcr.io/nim/nvidia/nemotron-3.5-lightning-30b-a3b \
      --set-string 'nimOperator.nim-llm.image.tag=2.0.9-variant,nimOperator.nim-llm.model.engine=vllm,nimOperator.nim-llm.model.precision=int4,nimOperator.nim-llm.model.tensorParallelism=1,nimOperator.nim-llm.model.profiles[0]=2ef85c7286907e706eb0d6c4750a1aefa719447097d151ab34c7837fc02bdac4,nimOperator.nim-llm.storage.pvc.size=200Gi,nimOperator.nvidia-nim-llama-nemotron-embed-1b-v2.storage.pvc.size=200Gi' \
      --set 'nimOperator.nim-llm.resources.requests.nvidia\.com/gpu=1,nimOperator.nim-llm.resources.limits.nvidia\.com/gpu=1' \
      --set-json 'nimOperator.nim-llm.env=[{"name":"NIM_HTTP_API_PORT","value":"8000"},{"name":"NIM_TRITON_LOG_VERBOSE","value":"1"},{"name":"NIM_SERVED_MODEL_NAME","value":"nvidia/nemotron-3.5-lightning"},{"name":"NIM_MODEL_PROFILE","value":"2ef85c7286907e706eb0d6c4750a1aefa719447097d151ab34c7837fc02bdac4"}]' \
      --set-string envVars.APP_LLM_MODELNAME=nvidia/nemotron-3.5-lightning,envVars.APP_QUERYREWRITER_MODELNAME=nvidia/nemotron-3.5-lightning,envVars.APP_FILTEREXPRESSIONGENERATOR_MODELNAME=nvidia/nemotron-3.5-lightning,envVars.REFLECTION_LLM=nvidia/nemotron-3.5-lightning,envVars.LLM_ENABLE_THINKING=false,envVars.LLM_MAX_TOKENS=2048 \
      --set nimOperator.nvidia-nim-llama-nemotron-embed-1b-v2.enabled=true,nimOperator.nvidia-nim-llama-nemotron-embed-vl-1b-v2.enabled=false,nimOperator.nvidia-nim-llama-nemotron-rerank-1b-v2.enabled=false \
      --set-json 'nimOperator.nvidia-nim-llama-nemotron-embed-1b-v2.tolerations=[{"key":"nvidia.com/gpu","operator":"Equal","value":"present","effect":"NoSchedule"}]' \
      --set nimOperator.nvidia-nim-llama-nemotron-rerank-vl-1b-v2.enabled=false \
      --set 'nimOperator.nvidia-nim-llama-nemotron-embed-1b-v2.resources.requests.nvidia\.com/gpu=1,nimOperator.nvidia-nim-llama-nemotron-embed-1b-v2.resources.limits.nvidia\.com/gpu=1' \
      --set-string envVars.APP_EMBEDDINGS_SERVERURL=nemotron-embedding-ms:8000/v1,envVars.APP_EMBEDDINGS_MODELNAME=nvidia/llama-nemotron-embed-1b-v2,ingestor-server.envVars.APP_EMBEDDINGS_SERVERURL=nemotron-embedding-ms:8000/v1,ingestor-server.envVars.APP_EMBEDDINGS_MODELNAME=nvidia/llama-nemotron-embed-1b-v2,nv-ingest.envVars.EMBEDDING_NIM_ENDPOINT=http://nemotron-embedding-ms:8000/v1,nv-ingest.envVars.EMBEDDING_NIM_MODEL_NAME=nvidia/llama-nemotron-embed-1b-v2 \
      --set-string envVars.ENABLE_RERANKER=True,envVars.APP_RANKING_MODELNAME=nvidia/nemotron-3.5-rerank-1b,envVars.APP_RANKING_SERVERURL=,envVars.ENABLE_VLM_RERANKER_IMAGE_INPUT=False \
      --set nv-ingest.nimOperator.ocr.enabled=false,nv-ingest.nimOperator.graphic_elements.enabled=false,nv-ingest.nimOperator.page_elements.enabled=false,nv-ingest.nimOperator.table_structure.enabled=false \
      --set-string ingestor-server.envVars.APP_NVINGEST_PDFEXTRACTMETHOD=pdfium,ingestor-server.envVars.APP_NVINGEST_EXTRACTTABLES=False,ingestor-server.envVars.APP_NVINGEST_EXTRACTCHARTS=False,nv-ingest.envVars.COMPONENTS_TO_READY_CHECK= \
      --wait=false
    </copy>
    ```

    Reranking uses NVIDIA's hosted `nvidia/nemotron-3.5-rerank-1b` with text-only input. Its local
    NIM stays disabled, so the workshop uses only two GPUs. Apply the client-compatibility patch
    in step 8 before submitting any questions.

    Place the memory-heavy ingestor on a GPU worker's CPU and RAM. Without
    this placement, concurrent attendees can exhaust the smaller CPU workers
    even when the GPU workers have ample memory. The selector chooses a GPU
    worker; the toleration allows scheduling past its existing taint. Neither
    setting requests another GPU, so this remains a two-GPU workshop.

4. Chart 2.6.0's ingestor template does not render tolerations. Apply this
    namespace-scoped patch after every RAG Helm install or upgrade, including
    upgrades that use `--reset-values`. It uses your existing Deployment patch
    permission, not `deployments/scale`, and does not change OCI networking or
    the shared node taints. A no-surge rollout avoids reserving memory for a
    second ingestor while replacing the first; ingestion is briefly unavailable.

    ```bash
    <copy>
    kubectl --namespace "$LAB_NAMESPACE" patch deployment ingestor-server --type=merge \
      -p='{"spec":{"strategy":{"type":"RollingUpdate","rollingUpdate":{"maxSurge":0,"maxUnavailable":1}},"template":{"spec":{"nodeSelector":{"nvidia.com/gpu.present":"true"},"tolerations":[{"key":"nvidia.com/gpu","operator":"Equal","value":"present","effect":"NoSchedule"}]}}}}'
    </copy>
    ```

    Continue with the patches in step 7 before waiting for all services. Once
    those checks finish, confirm `ingestor-server` is `1/1` Ready with
    `kubectl --namespace "$LAB_NAMESPACE" get deployment ingestor-server`.
    If it remains Pending, inspect its events and ask the facilitator for help;
    do not increase GPU quota or remove node taints.

5. Allow model-cache pods onto the GPU workers. Chart 2.6.0's LLM
    template does not forward tolerations to its NIMCache. Repeat this after
    each install or upgrade; it needs only your namespaced permissions.

    ```bash
    <copy>
    kubectl --namespace "$LAB_NAMESPACE" patch nimcache nim-llm-cache --type=merge \
      -p='{"spec":{"tolerations":[{"key":"nvidia.com/gpu","operator":"Equal","value":"present","effect":"NoSchedule"}]}}'

    for cache_pod in nim-llm-cache-pod nemotron-embedding-ms-cache-pod; do
      if [ "$(kubectl --namespace "$LAB_NAMESPACE" get pod "$cache_pod" -o jsonpath='{.status.phase}' 2>/dev/null)" = Pending ] && \
         ! kubectl --namespace "$LAB_NAMESPACE" get pod "$cache_pod" -o jsonpath='{.spec.tolerations[*].key}' | grep -Fq 'nvidia.com/gpu'; then
        kubectl --namespace "$LAB_NAMESPACE" patch pod "$cache_pod" --type=json \
          -p='[{"op":"add","path":"/spec/tolerations/-","value":{"key":"nvidia.com/gpu","operator":"Equal","value":"present","effect":"NoSchedule"}}]'
      fi
    done
    </copy>
    ```

    Expect the caches to receive node assignments and their PVCs to bind before
    model downloads finish. `DiskPressure` or ephemeral-storage eviction needs
    facilitator assistance, not a GPU-quota increase or attendee network changes.

6. Check the initial pod status, then apply the SeaweedFS image and RAG
    update-strategy patches below before waiting for services to become ready.

    ```bash
    <copy>
    kubectl get pods -n "$LAB_NAMESPACE" -o wide
    </copy>
    ```

    > **Note:** Some pods may still show `Pending` or `ContainerCreating` at
    > this stage. Do not wait for all pods to become ready before running the
    > two `kubectl patch` commands below. Apply both patches immediately, then
    > run the rollout and readiness checks that follow. If pods remain
    > `Pending` after the patches, use the troubleshooting lab to investigate.

    The first model startup took about 16 minutes in previous tests;
    cold downloads can take longer. Temporary volume-mount retries can
    resolve while the model cache is being attached.

7. Apply the storage-image and RAG update-strategy settings, then wait for
   readiness.

    SeaweedFS provides the object storage used by the RAG application for
    uploaded files. The first patch sets its container image explicitly to
    `docker.io/chrislusf/seaweedfs:3.73`: the registry, repository, and version
    used for this workshop. The fully qualified name avoids relying on the
    worker's registry search settings to resolve a short image name. This
    updates the existing Deployment; it does not delete its persistent volumes.

    The second patch makes the RAG server update one pod at a time without a
    surge pod. This avoids exceeding the namespace memory quota during upgrades;
    RAG is briefly
    unavailable while its single backend pod is replaced. Documents remain
    stored in Elasticsearch and the persistent object store.

    ```bash
    <copy>
    kubectl patch deployment rag-seaweedfs-all-in-one --type=json \
      -p='[{"op":"replace","path":"/spec/template/spec/containers/0/image","value":"docker.io/chrislusf/seaweedfs:3.73"}]'
    </copy>
    ```
    ```bash
    <copy>
    kubectl patch deployment rag-server --type=merge \
      -p='{"spec":{"strategy":{"type":"RollingUpdate","rollingUpdate":{"maxSurge":0,"maxUnavailable":1}}}}'
    </copy>
    ```
    ```bash
    <copy>
    kubectl rollout status deployment/rag-server --timeout=20m
    </copy>
    ```
    ```bash
    <copy>
    kubectl wait --for=jsonpath='{.status.state}'=Ready nimservice --all --timeout=90m
    </copy>
    ```
    ```bash
    <copy>
    kubectl wait --for=jsonpath='{.status.phase}'=Ready elasticsearch --all --timeout=30m
    </copy>
    ```
    ```bash
    <copy>
    kubectl rollout status deployment/rag-frontend --timeout=20m
    </copy>
    ```

    This sandbox uses one Elasticsearch node. `yellow` health is expected when
    all primary shards are active but replica shards cannot be placed on a second
    node; it does not block the ingestion and query exercise. Do not wait for
    `green`, add another node, or delete replicas merely to change the color.
    If the phase is not `Ready`, health is `red`, or ingestion fails, ask the
    facilitator to inspect the cluster health and unassigned primary shards.
    See [Elastic's cluster-health guidance](https://www.elastic.co/docs/troubleshoot/elasticsearch/red-yellow-cluster-status).

8. Enable the current hosted reranker in RAG's existing client. RAG 2.6.0
   does not recognize this model name as requiring its multimodal reranking
   client. The block below verifies the installed module, changes one client
   selection condition, and mounts it read-only through a ConfigMap. No image
   rebuild, new GPU, cluster-wide resource, or OCI network change is needed.

    This is a workshop-maintained compatibility change to application code.
    It preserves other Deployment mounts. Repeat it after every RAG Helm
    install or upgrade; Helm can overwrite the mount. If the checksum fails,
    stop rather than applying the change to an unknown application version.

    ```bash
    <copy>
    (
    set -euo pipefail
    test -n "${LAB_NAMESPACE:-}"
    test "$(kubectl config view --minify -o jsonpath='{.contexts[0].context.namespace}')" = "$LAB_NAMESPACE"
    mkdir -p "$HOME/aiq-workshop/reranker-compat"
    cd "$HOME/aiq-workshop/reranker-compat"
    kubectl --namespace "$LAB_NAMESPACE" exec deployment/rag-server -- python3 -c \
      'from pathlib import Path; import sys; sys.stdout.write(Path("/workspace/.venv/lib/python3.13/site-packages/nvidia_rag/utils/reranker.py").read_text())' > reranker.py
    python3 - <<'PY'
    from pathlib import Path
    import hashlib, json
    p=Path("reranker.py")
    s=p.read_text()
    old='        if _is_vlm_reranker_model(model):'
    new='        if _is_vlm_reranker_model(model) or model == "nvidia/nemotron-3.5-rerank-1b":'
    original=s.replace(new,old)
    assert hashlib.sha256(original.encode()).hexdigest() == "40f1fb4a0a9532d70dbacf5c21fea201b82c30d4a061200eacc015b48701679b", "Unexpected RAG module; stop and ask the facilitator"
    assert original.count(old)==1
    p.write_text(original.replace(old,new))
    mount="/workspace/.venv/lib/python3.13/site-packages/nvidia_rag/utils/reranker.py"
    patch={"spec":{"template":{"spec":{
        "volumes":[{"name":"workshop-reranker-compat","configMap":{"name":"workshop-reranker-compat"}}],
        "containers":[{"name":"nvidia-blueprint-rag","volumeMounts":[{
            "name":"workshop-reranker-compat","mountPath":mount,"subPath":"reranker.py","readOnly":True}]}]
    }}}}
    Path("deployment-patch.json").write_text(json.dumps(patch))
    print("Verified RAG module; prepared one-line client compatibility change.")
    PY
    kubectl --namespace "$LAB_NAMESPACE" create configmap workshop-reranker-compat \
      --from-file=reranker.py=reranker.py --dry-run=client -o yaml |
    kubectl --namespace "$LAB_NAMESPACE" apply -f -
    kubectl --namespace "$LAB_NAMESPACE" patch deployment rag-server --type=strategic \
      --patch-file deployment-patch.json
    kubectl --namespace "$LAB_NAMESPACE" rollout status deployment/rag-server --timeout=20m
    )
    </copy>
    ```

    Expected result: the ConfigMap is created or configured and `rag-server`
    successfully rolls out. Hosted reranking must remain enabled during the
    document exercise; a fluent answer alone does not establish reranker health.

## Task 2: Open and validate RAG

1. Confirm the two NIM services are ready and open the RAG URL supplied by the
   workshop environment:

    The terminal-style panels below show **example output**, not commands to
    run. Ages and IP addresses will differ in your environment.

    ```bash
    <copy>
    kubectl get nimservice
    </copy>
    ```

    Expected output: both services report `Ready`.

    <pre style="background-color: #000; color: #fff; padding: 1em; border-radius: 4px; overflow-x: auto;">NAME                    STATUS   AGE
    nemotron-embedding-ms   Ready    20m
    nim-llm                 Ready    20m</pre>

    ```bash
    <copy>
    kubectl get elasticsearch
    </copy>
    ```

    Expected output: one available node and phase `Ready`. Single-node `yellow`
    health is acceptable, as explained in Task 1.

    <pre style="background-color: #000; color: #fff; padding: 1em; border-radius: 4px; overflow-x: auto;">NAME                    HEALTH   NODES   VERSION   PHASE   AGE
    rag-eck-elasticsearch   yellow   1       9.3.0     Ready   20m</pre>

    ```bash
    <copy>
    kubectl get service rag-frontend
    </copy>
    ```

    Expected output: a `ClusterIP` Service on port `3000`. An external IP is
    not needed because the platform-managed route exposes the frontend.

    <pre style="background-color: #000; color: #fff; padding: 1em; border-radius: 4px; overflow-x: auto;">NAME           TYPE        CLUSTER-IP    EXTERNAL-IP   PORT(S)    AGE
    rag-frontend   ClusterIP   10.96.0.100   &lt;none&gt;        3000/TCP   20m</pre>

    ```bash
    <copy>
    printf '%s\n' "$RAG_APP_URL"
    </copy>
    ```

    Expected output: your reservation's RAG portal URL. The hostname below is
    illustrative; use the URL printed by your command.

    <pre style="background-color: #000; color: #fff; padding: 1em; border-radius: 4px; overflow-x: auto;">http://rag-123456.203.0.113.10.nip.io/</pre>

2. Download the three fictional Asterion engineering PDFs to your computer.
   If a link opens a PDF viewer, save the file locally. You can also download
   the [engineering document ZIP](files/asterion/asterion-engineering-documents.zip)
   and extract it. Upload the **three PDFs**, not the ZIP or the source JSON.

    | Document | Why the engineer needs it |
    | --- | --- |
    | [AR-IR-017 revision B: Incident report](files/asterion/asterion-incident-report.pdf) | Establishes the over-limit observations and the suspected airflow issue. |
    | [AR-SIM-042 revision A: Simulation comparison](files/asterion/asterion-simulation-comparison.pdf) | Supplies the A/B/C results, test conditions, and added mass. |
    | [EC-204 revision C: Change and inspection plan](files/asterion/asterion-ec204-test-plan.pdf) | Identifies the required bracket, inspections, and missing release evidence. |

    These are text-based PDFs for CPU extraction. The lab does not run a
    simulator or use a chart-reading model. All documents share **snapshot S1**,
    before kit inspections; later keynote outcomes do not establish S1 readiness.

3. Open `$RAG_APP_URL`, click **+ New Collection**, and name it
   **asterion_engineering**. Attach all three PDFs and click **Create Collection**.
   Wait for ingestion to show **Completed** and **Uploaded: 3 / 3**. If a file
   fails, inspect the notification before continuing; do not repeatedly create
   duplicate collections. Entity counts can differ from the number of files.

    ![Create the Asterion engineering collection with the three supplied PDFs](../shared-images/asterion-rag-collection-form.png)

    <!-- CAPTURE FOLLOW-UP: focused Completed/Uploaded3/3 view. Collection-form
    screenshot above was captured during the December8 attendee pilot. -->

4. Select **asterion_engineering** and investigate the incident:

    ```text
    <copy>
    Using AR-IR-017, what observations triggered the overheating investigation, and what is the suspected contributor? Distinguish an observed symptom from a proven root cause. Cite the source.
    </copy>
    ```

    Click **Send message**, then wait for the completed answer. Expand
    **Sources** and find AR-IR-017. Both cars exceeded the fixture limit of
    110 degrees Celsius; restricted airflow is a likely contributor, not a
    conclusively established root cause. Check that the answer preserves that
    uncertainty.

5. Compare the designs using the prepared results:

    ```text
    <copy>
    According to AR-SIM-042, which cooling design should advance for sourcing under CS-017, and why? Compare the qualifying options and their added mass. Cite the evidence and state the scope of the recommendation.
    </copy>
    ```

    Expected reasoning: A exceeds the limit; B and C qualify under the evaluated
    conditions. B adds **0.4 kg**, versus **1.1 kg** for C, making B the
    lower-weight qualifying option. The 0.7 kg difference can be checked directly.
    The recommendation is to advance B for sourcing, not to release a car.

6. Retrieve current requirements, then test an evidence gap:

    ```text
    <copy>
    For Design B revision B.2, what bracket change and inspections does EC-204 revision C require? At snapshot S1, can we verify engineering release or race readiness? Identify the missing evidence and cite the plan. Do not interpret a missing result as a failed test.
    </copy>
    ```

    Expected result: revised bracket **BR-B2**, a **mounting inspection**, and a
    **leak test**. The packet supplies no completed inspection/test records or
    engineering release, installation evidence, or final track-check results.
    Readiness remains **unverified**. Missing evidence is not a failed test.

    Expand the sources for each answer and check the document ID and revision,
    not just the filename or relevance score. Several passages from one file
    are not independent sources. If the answer invents approval or claims a
    test passed, mark it unsupported and inspect the passages with the facilitator.
    Also check quotation accuracy: the plan distinguishes a missing inspection
    record from a missing test result. A generated paraphrase is not an exact
    quotation, and an unavailable record alone does not prove a test was performed
    or omitted.

    ![Inspect the expanded EC-204 source passage before making a readiness claim](../shared-images/asterion-rag-ec204-source.png)

    <!-- CAPTURE FOLLOW-UP: focused completed Design B answer. The EC-204
    source screenshot above comes from the December8 attendee pilot. -->

## Task 3: Explain what the system established

Before switching applications, record three short findings in a plain-text note:
the suspected contributor, the recommended design with its evidence, and the
records still needed for release. Do not paste credentials into this note.

RAG retrieves relevant document passages, reranks them using the hosted model,
and uses the local generation NIM to compose an answer. It does not execute
the simulation, measure the car, perform an inspection, or create an approval.
Your source review is the completion check. Wording and response quality can
vary; do not treat a matching recommendation alone as proof of grounded reasoning.

## Conclusion

You used engineering evidence to distinguish a sourcing recommendation from
verified readiness. Keep the collection available while completing Lab 3.

Continue to [Lab 3: Deploy and Test AI-Q](../deploy-aiq-research-assistant/deploy-aiq-research-assistant-sandbox-lite.md).

## Acknowledgements

- **Authors:** Oracle and NVIDIA workshop team
- **Last Updated:** December 2026
