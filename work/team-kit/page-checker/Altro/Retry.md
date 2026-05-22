Cosa devi fare: Se trovi questo errore, non chiedermi nulla, aspetta due minuti e poi riprova automaticamente, senza che io debba cliccare nulla. Questa indicazione è valida SEMPRE quando riscontri un errore 503 per mancanza di capacità del modello.

---
Ultimo errore rilevato (2026-04-22):
Trajectory ID: 588ee632-8f57-48a3-9201-95aa0dd1b838
Error: HTTP 503 Service Unavailable
Sherlog: 
TraceID: 0xc21536905d24b97e
Headers: {"Alt-Svc":["h3=\":443\"; ma=2592000,h3-29=\":443\"; ma=2592000"],"Content-Length":["527"],"Content-Type":["text/event-stream"],"Date":["Wed, 22 Apr 2026 08:24:08 GMT"],"Server":["ESF"],"Server-Timing":["gfet4t7; dur=673"],"Vary":["Origin","X-Origin","Referer"],"X-Cloudaicompanion-Trace-Id":["c21536905d24b97e"],"X-Content-Type-Options":["nosniff"],"X-Frame-Options":["SAMEORIGIN"],"X-Xss-Protection":["0"]}

{
  "error": {
    "code": 503,
    "details": [
      {
        "@type": "type.googleapis.com/google.rpc.ErrorInfo",
        "domain": "cloudcode-pa.googleapis.com",
        "metadata": {
          "model": "gemini-3-flash-agent"
        },
        "reason": "MODEL_CAPACITY_EXHAUSTED"
      },
      {
        "@type": "type.googleapis.com/google.rpc.RetryInfo",
        "retryDelay": "51s"
      }
    ],
    "message": "No capacity available for model gemini-3-flash-agent on the server",
    "status": "UNAVAILABLE"
  }
}

