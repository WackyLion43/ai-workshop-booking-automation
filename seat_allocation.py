# Sort requests from earliest to latest
requests = sorted(
    enumerate(_items),
    key=lambda pair: int(pair[1]["json"]["received_ms"])
)

# Store the remaining seats for each session
remaining = {}

# Keep track of requests already processed
processed = set()

# Store the final booking decisions
results = []

for index, item in requests:
    row = item["json"]

    request_id = row["request_id"].strip()

    if not request_id:
        raise ValueError("Missing Request ID")

    # Skip duplicate requests
    if request_id in processed:
        continue

    processed.add(request_id)

    code = row["session_code"].strip()
    seats = int(row["seats_requested"])

    if not code or seats < 1:
        raise ValueError(f"Check the IF branch for {request_id}")

    # Initialise each session's capacity once
    if code not in remaining:
        remaining[code] = int(row["opening_seats"])

    available = remaining[code]

    # Booking logic
    if seats <= available:
        outcome = "Confirmed"
        remaining[code] -= seats
        reason = f"Booked {seats} seats successfully"

    else:
        outcome = "Waitlisted"
        reason = f"Requested {seats}. Seats available: {available}."

    # Prepare the output for Google Sheets
    results.append({
        "json": {
            "Request ID": request_id,
            "Requester": row["requester"],
            "Session code": code,
            "Seats requested": seats,
            "Outcome": outcome,
            "Reason or question": reason
        },
        "pairedItem": {"item": index}
    })

return results