
def inspect_images(image_paths):

    print("\nMODEL PLACEHOLDER")
    print(f"Received {len(image_paths)} images:")

    for path in image_paths:
        print(f" - {path}")

    # Temporary test result
    result = "GOOD"

    print(f"Test classification: {result}")

    return {
        "is_anomalous": result == "BAD",
        "label": result
    }




# from pathlib import Path

# from anomalib.models import Patchcore
# from anomalib.engine import Engine
# from anomalib.data import PredictDataset


# # Locate model checkpoint
# PROJECT_ROOT = Path(__file__).resolve().parent.parent
# MODEL_DIR = PROJECT_ROOT / "models" / "patchcore"

# # Must match the image size used during training
# IMAGE_SIZE = (256, 256)


# def find_checkpoint():

#     if not MODEL_DIR.exists():
#         raise FileNotFoundError(
#             f"Model directory not found: {MODEL_DIR}"
#         )

#     checkpoints = list(MODEL_DIR.rglob("*.ckpt"))

#     if not checkpoints:
#         raise FileNotFoundError(
#             f"No .ckpt file found inside {MODEL_DIR}"
#         )

#     # Prefer the standard Anomalib checkpoint name
#     preferred = [
#         p for p in checkpoints
#         if p.name == "model.ckpt"
#     ]

#     if preferred:
#         checkpoint = preferred[0]
#     elif len(checkpoints) == 1:
#         checkpoint = checkpoints[0]
#     else:
#         raise RuntimeError(
#             "Multiple checkpoints found. Keep only the intended "
#             "checkpoint or specify which one to use."
#         )

#     print(f"Using checkpoint: {checkpoint}")

#     return checkpoint


# def inspect_images(image_paths):

#     image_paths = [Path(p) for p in image_paths]

#     if not image_paths:
#         raise ValueError("No images provided.")

#     # All four processed images should be in the same folder
#     image_dir = image_paths[0].parent

#     for path in image_paths:
#         if not path.exists():
#             raise FileNotFoundError(f"Image not found: {path}")

#         if path.parent != image_dir:
#             raise ValueError("All images must be in the same folder.")

#     checkpoint = find_checkpoint()

#     print("Loading PatchCore...")

#     model = Patchcore()
#     engine = Engine()

#     # Create prediction dataset
#     dataset = PredictDataset(
#         path=str(image_dir),
#         image_size=IMAGE_SIZE
#     )

#     print("Running anomaly detection...")

#     predictions = engine.predict(
#         model=model,
#         dataset=dataset,
#         ckpt_path=str(checkpoint),
#         return_predictions=True
#     )

#     if predictions is None:
#         raise RuntimeError("PatchCore returned no predictions.")

#     results = []

#     for prediction in predictions:

#         label = int(prediction.pred_label.item())
#         score = float(prediction.pred_score.item())

#         result = {
#             "is_anomalous": label == 1,
#             "score": score,
#             "label": "BAD" if label == 1 else "GOOD"
#         }

#         results.append(result)

#         print(
#             f"{result['label']} | "
#             f"Anomaly score: {score:.4f}"
#         )

#     # Overall screw result: any anomalous image makes the screw BAD
#     screw_bad = any(r["is_anomalous"] for r in results)

#     print("\nFINAL RESULT:", "BAD" if screw_bad else "GOOD")

#     return {
#         "is_anomalous": screw_bad,
#         "label": "BAD" if screw_bad else "GOOD",
#         "image_results": results
#     }
