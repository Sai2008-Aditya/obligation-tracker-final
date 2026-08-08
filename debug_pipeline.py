from backend.engine.pipeline import ObligationPipeline

pipeline = ObligationPipeline()

text = """
The Supplier shall deliver the software by 30 June 2026.
Payment must be received within 14 days.
The Contractor shall maintain insurance.
"""

print("Starting pipeline...")

clauses = pipeline.segmentation.process(text)
print("Segmentation:", clauses)

obligations = pipeline.detection.process(clauses)
print("Detection:", obligations)

obligations = pipeline.extraction.process(obligations)
print("Extraction:", obligations)

obligations = pipeline.date_resolution.process(obligations)
print("Dates:", obligations)

obligations = pipeline.risk_scoring.process(obligations)
print("Risk:", obligations)

result = pipeline.dashboard.process(obligations)
print("Dashboard:", result)