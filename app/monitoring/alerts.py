from app.incidents.incident_manager import create_incident


def generate_alerts(latency_summary, error_summary, drift_summary):
    """
    Generate incidents based on monitoring results.
    """

    alerts = []

    monitoring_results = [
        {
            "source": "Latency Monitoring",
            "title": "High Latency Detected",
            "description": "Prediction latency exceeded the normal threshold.",
            "status": latency_summary.get("status")
        },
        {
            "source": "Error Monitoring",
            "title": "High Error Rate Detected",
            "description": "API request error rate exceeded the normal threshold.",
            "status": error_summary.get("status")
        },
        {
            "source": "Data Drift Monitoring",
            "title": "Data Drift Detected",
            "description": "Data distribution has changed significantly.",
            "status": drift_summary.get("status")
        }
    ]

    for result in monitoring_results:

        severity = result["status"]

        # Ignore normal and insufficient-data results
        if severity not in ["Warning", "Critical"]:
            continue

        incident = create_incident(
            title=result["title"],
            description=result["description"],
            severity=severity,
            source=result["source"]
        )

        alerts.append({
            "source": result["source"],
            "severity": severity,
            "incident": incident
        })

    return alerts