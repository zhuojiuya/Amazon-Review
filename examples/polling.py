"""
Example: Manual polling and iterating over all reviews with pagination.
"""
import time
from reveyes import ReveyesClient

API_KEY = "your_api_key_here"

client = ReveyesClient(api_key=API_KEY)

# Submit task
task = client.fetch_reviews([
    {"asin": "B08N5WRWNW", "marketplace": "US", "pages": 5},
])
print(f"Task ID: {task.task_id}  |  pre_deduct: {task.pre_deduct} credits")

# Manual polling loop
while True:
    result = client.get_task_result(task.task_id)
    print(f"Status: {result.status}  |  {result.finished_asins}/{result.total_asins} ASINs done")
    if result.is_done:
        break
    time.sleep(5)

print(f"\nTotal reviews: {result.reviews.total}")

# Iterate all reviews across pages
print("\n--- All reviews (via iter_all_reviews) ---")
for i, review in enumerate(client.iter_all_reviews(task.task_id, page_size=100), 1):
    print(f"{i:>4}. [{review.marketplace}] {review.asin}  ★{review.rating}  {review.title or '(no title)'}")
