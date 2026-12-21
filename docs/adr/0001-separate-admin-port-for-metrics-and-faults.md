# ADR-0001: Separate Admin & Metrics Port (`:8081`)

Expose `/metrics`, `/healthz`, `/readyz`, and fault controls on `:8081` while public API traffic sits on `:8080`, paired with Kubernetes `NetworkPolicy` isolation.
