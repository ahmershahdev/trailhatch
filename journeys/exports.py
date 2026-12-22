from datetime import date, datetime, time, timedelta, timezone
from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from .planning import estimate


def calendar(trip):
    def safe(value):
        return str(value).replace("\\", "\\\\").replace("\r", "").replace("\n", "\\n").replace(";", "\\;").replace(",", "\\,")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Trailhatch//Itinerary//EN", "CALSCALE:GREGORIAN"]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for day in trip.itinerary:
        for index, activity in enumerate(day["activities"]):
            start = datetime.combine(date.fromisoformat(day["date"]), time.fromisoformat(activity["time"]))
            end = start + timedelta(minutes=activity["minutes"])
            lines.extend(["BEGIN:VEVENT", f"UID:{trip.pk}-{day['date']}-{index}@trailhatch.ahmershah.dev",
                          f"DTSTAMP:{stamp}", f"DTSTART:{start:%Y%m%dT%H%M%S}", f"DTEND:{end:%Y%m%dT%H%M%S}",
                          "SUMMARY:" + safe(activity["name"]), "END:VEVENT"])
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


def pdf(trip):
    output = BytesIO()
    styles = getSampleStyleSheet()
    paragraphs = [Paragraph("TRAILHATCH", styles["Heading2"]), Paragraph(escape(trip.title), styles["Title"]),
                  Paragraph(f"Estimated total: USD {estimate(trip)['total']}", styles["Normal"])]
    for day in trip.itinerary:
        paragraphs.append(Paragraph(day["date"], styles["Heading2"]))
        for activity in day["activities"]:
            paragraphs.append(Paragraph(escape(f"{activity['time']}  {activity['name']} — USD {activity['cost']}"), styles["Normal"]))
        if day["note"]:
            paragraphs.append(Paragraph(escape(day["note"]), styles["Normal"]))
        paragraphs.append(Spacer(1, 12))
    SimpleDocTemplate(output, pagesize=A4).build(paragraphs)
    return output.getvalue()
