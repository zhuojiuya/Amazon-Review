"""
Example: Submit a review scraping task and wait for results.
"""
from reveyes import ReveyesClient

API_KEY = "your_api_key_here"

client = ReveyesClient(api_key=API_KEY)

# Submit task — scrape 2 pages of reviews for two ASINs
task = client.fetch_reviews([
    {"asin": "B08N5WRWNW", "marketplace": "US", "pages": 2},
    {"asin": "B09G9FPHY6", "marketplace": "DE", "pages": 1, "filter_star": "critical"},
])

print(f"Task submitted: {task.task_id}")
print(f"Credits pre-deducted: {task.pre_deduct}")

# Wait for completion (polls every 5 seconds, up to 5 minutes)
print("Waiting for task to complete...")
result = client.wait_for_task(task.task_id, poll_interval=5, timeout=300)

print(f"\nDone! Collected {result.reviews.total} reviews from {result.total_asins} ASINs")
print(f"Actual credits consumed: {result.actual_deduct}")

# Print first 5 reviews
for review in result.reviews.data[:5]:
    stars = "★" * (review.rating or 0)
    print(f"\n[{review.marketplace}] {review.asin} {stars}")
    print(f"  {review.title}")
    print(f"  {(review.review_content or '')[:120]}...")
