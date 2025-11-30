import json
from typing import Dict, Any
from src.utils.metrics import load_data, summarize
from src.utils.logger import log_event


class DataAgent:
    """
    Loads and summarizes the FB Ads dataset.
    Responsible only for:
        - Reading CSV
        - Producing data summary used by other agents
        - Logging activity
    """

    def __init__(self, data_path: str):
        self.data_path = data_path
        self.dataframe = None
        self.summary = None

    def load(self) -> Dict[str, Any]:
        """
        Load CSV into pandas DataFrame.
        """
        log_event("data_agent", {"status": "loading", "path": self.data_path})

        try:
            self.dataframe = load_data(self.data_path)
            log_event("data_agent", {"status": "loaded", "shape": self.dataframe.shape})
            return {"status": "success", "shape": self.dataframe.shape}
        except Exception as e:
            log_event("data_agent_error", {"error": str(e)})
            return {"status": "error", "message": str(e)}

    def generate_summary(self) -> Dict[str, Any]:
        """
        Produce dataset summary (slopes, low-CTR campaigns, distributions).
        """
        if self.dataframe is None:
            return {"status": "error", "message": "Data not loaded"}

        try:
            summary = summarize(self.dataframe)
            self.summary = summary

            log_event("data_agent_summary", {
                "status": "summary_generated",
                "weekly_roas_slope": summary["weekly"]["roas_slope"],
                "weekly_ctr_slope": summary["weekly"]["ctr_slope"],
                "num_low_ctr_campaigns": len(summary["low_ctr_campaigns"])
            })

            return summary
        except Exception as e:
            log_event("data_agent_error", {"summary_error": str(e)})
            return {"status": "error", "message": str(e)}

    def dump_summary(self, output_path="outputs/data_summary.json"):
        """
        Save summary to file for reproducibility.
        """
        if self.summary is None:
            return {"status": "error", "message": "No summary generated"}

        try:
            with open(output_path, "w") as f:
                json.dump(self.summary, f, indent=2)

            log_event("data_agent_dump", {"output_path": output_path})
            return {"status": "success", "path": output_path}

        except Exception as e:
            log_event("data_agent_error", {"dump_error": str(e)})
            return {"status": "error", "message": str(e)}
