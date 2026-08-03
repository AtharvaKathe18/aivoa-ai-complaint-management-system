# Sample Data

This directory contains sample complaint text files for testing the AIVOA complaint intake workflow.

## Files

| File | Scenario |
|------|----------|
| `complaint_001.txt` | Amoxicillin Capsules 500mg — discoloration, batch AMX240602, pharmacy complaint |
| `complaint_002.txt` | Pediatric Vitamin D3 Syrup — bitter taste + particles, hospital complaint |

## Usage

```bash
# Upload via API
curl -F "file=@sample_data/complaint_001.txt" http://localhost:8000/api/complaints/upload

# Or create from text
curl -X POST http://localhost:8000/api/complaints/text \
  -H "Content-Type: application/json" \
  -d '{"text": "<paste complaint text here>", "source": "text"}'
```

## Data Privacy

All sample data is synthetic and contains no real personal information. See
`07_Demo_Data/Data_Privacy_Checklist.md` for the privacy assessment.
