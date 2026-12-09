import os
import time
from datetime import date

from flask import Flask,jsonify,request


"""
Mock Certificate verification

Emulating an external certificate verification company,
The marketplace's 'organicRequest' worker sends it a refernce number and
gets back whether the certificate is valid or not
"""

app = Flask(__name__)

CERTIFICATES = { #active, suspended
    "ORG-GB-1001" : {"status" : "active", "expires" : "2027-06-30"}, #active
    "ORG-GB-1002" : {"status" : "active", "expires" : "2027-07-12"}, #active
    "ORG-GB-2001" : {"status" : "active", "expires" : "2026-09-04"}, #expired
    "ORG-GB-3001" : {"status" : "suspended", "expires" : "2027-11-24"} #suspended
}

state = {
    "outage" : os.getenv("START_IN_OUTAGE","false").lower() == "true",
    "delay" : 0.0, #slow repsone 
}



@app.post("/verify")
def verify():
    if state["outage"]:
        return jsonify(error="service is temporarily unavailable"), 503
    if state["delay"]:
        time.sleep(state["delay"])

    data = request.get_json(silent=True) or {}
    ref = str(data.get('referenceNumber') or "").strip().upper()
    if not ref:
        return jsonify(error="Reference Number is Required")

    cert = CERTIFICATES.get(ref)
    if cert is None:
        return jsonify(referenceNumber=ref, verified=False, reason="Certificate Not Found")

    if cert["status"] != "active": #checks status
        reason = f"Certificate {cert['status']}"
    elif date.fromisoformat(cert["expires"]) < date.today(): #checks date
        reason = "Certificate Expired"
    else: #cert is valid
        reason = None

    return jsonify(
        refenceNumber=ref,
        verified=reason is None,
        expires=cert["expires"],
        reason=reason,
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT","5001")))

