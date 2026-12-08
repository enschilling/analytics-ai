# Lab 4: Troubleshoot and Clean Up Workshop Resources

## Introduction

Diagnose namespace-scoped issues and remove the workshop applications when you
have finished. This lab does not delete shared OCI or Kubernetes infrastructure.

### Objectives

- Recognize issues that require facilitator assistance.
- Uninstall AI-Q and RAG while preserving the platform and retained data.

Estimated Time: 10 minutes.

## Prerequisites

Use the same namespace and kubeconfig from Lab 1. Perform cleanup only after
finishing the application tests or when the instructor asks you to stop.

## Task 1: Review the engineering outcome

Before removing the apps, explain why Design B can advance for sourcing while
race readiness remains unverified. Identify the document behind each finding
and distinguish missing results from failed tests. Public technical research
adds context; it does not replace kit-level inspections or approvals.

## Task 2: Troubleshoot Workshop Applications

- A missing `Elasticsearch` or `NIMService` API is a platform issue. Do not try
  to install cluster-wide operators from the attendee account.
- If a NIM model is not ready, inspect its status, pods, and namespace events:

    ```bash
    <copy>
    kubectl get nimservice
    </copy>
    ```

    ```bash
    <copy>
    kubectl describe nimservice
    </copy>
    ```

    ```bash
    <copy>
    kubectl get pods -o wide
    </copy>
    ```

    ```bash
    <copy>
    kubectl get events --sort-by=.metadata.creationTimestamp | tail -50
    </copy>
    ```

- If either portal URL resolves but returns a temporary error, verify the
  matching frontend deployment and Service endpoints. Do not create a new
  load balancer or alter Istio routing.
- If kubeconfig download returns `NotAuthorizedOrNotFound` immediately
  after provisioning, wait a minute and retry. If it persists, ask the
  facilitator to check the reservation IAM policy and assigned cluster.
- Namespaced NetworkPolicy permissions are required for the chart's Redis
  policy. They do not allow changes to OCI VCNs, subnets, or load balancers.
- If a hosted NVIDIA endpoint returns HTTP 410, check with the facilitator
  for the approved model configuration. Do not regenerate keys or bypass the
  module checksum. A 401/403 requires a separate credential/entitlement check.
- The reranker compatibility mount must be reapplied after Helm upgrades.
  If reranking fails, a generated answer alone does not complete the lab.

## Task 3: Clean Up Workshop Resources

- To remove application resources before your reservation ends:

    ```bash
    <copy>
    helm --namespace "$LAB_NAMESPACE" uninstall aiq210-frag
    </copy>
    ```

    ```bash
    <copy>
    helm --namespace "$LAB_NAMESPACE" uninstall rag
    </copy>
    ```

  After both releases are removed, delete only the two ConfigMaps you
  created outside Helm:

    ```bash
    <copy>
    kubectl --namespace "$LAB_NAMESPACE" delete configmap \
      aiq-workshop-config workshop-reranker-compat --ignore-not-found
    </copy>
    ```

  PersistentVolumeClaims can retain data. Delete them only if the lab
  administrator confirms that the data is no longer needed.

## Conclusion

The Helm application releases have been removed. PersistentVolumeClaims may
retain data; do not delete the shared namespace, cluster, load balancer, or
network resources. Use **Need Help?** for additional assistance.

## Acknowledgements

- **Authors:** Oracle and NVIDIA workshop team
- **Last Updated:** December 2026
