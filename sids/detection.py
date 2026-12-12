from sids.predictor import load_model, predict_flow


class DetectionEngine:

    def __init__(self):
        self.model = load_model()

    def analyse_expired_flows(self, expired_flows):

        results = []

        for item in expired_flows:

            features = item["features"]

            prediction = predict_flow(self.model, features)

            result = {
                "flow_key": item["flow_key"],
                "prediction": prediction["prediction"],
                "confidence": prediction["confidence"],
                "features": features
            }

            results.append(result)

        return results