"""Pitch Deck Generator - Turn a short brief into a clear investor deck"""
from flask import Response, flash, redirect, request, session, url_for
import kit
from kit import create_app as _create_app, execute, get_row, insert, money, one, page, query, rows, update_row
import os

def build_slides(deck):
    company = deck.get("company") or "Your company"
    audience = deck.get("audience") or "customers"
    problem = deck.get("problem") or "A problem worth solving"
    solution = deck.get("solution") or "A focused solution"
    market = deck.get("market") or "A growing market"
    traction = deck.get("traction") or "Early signal from real users"
    ask = deck.get("ask") or "Raising a seed round"
    return [
        ("%s" % company, ["%s for %s" % (solution.split(".")[0], audience), "Investor overview"]),
        ("The problem", [problem, "Today the workaround is slow, manual and expensive."]),
        ("Our solution", [solution, "Built around one clear workflow instead of a pile of features."]),
        ("Market", [market, "Start in Rwanda, expand across East Africa."]),
        ("Traction", [traction, "Measured weekly, not vanity metrics."]),
        ("Team", ["Small team, direct access to users.", "Shipping every week."]),
        ("The ask", [ask, "Use of funds: product, distribution and hiring."]),
    ]


def deck_markdown(deck):
    lines = ["# %s - pitch deck" % (deck.get("company") or "Company"), ""]
    for heading, bullets in build_slides(deck):
        lines.append("## " + heading)
        for bullet in bullets:
            lines.append("- " + bullet)
        lines.append("")
    return "\n".join(lines)

SPEC = {'title': 'Pitch Deck Generator', 'subtitle': 'Turn a short brief into a clear investor deck', 'home_note': 'Generate a deck, then export it as Markdown.', 'tables': {'decks': {'label': 'Decks', 'display': 'company', 'columns': {'company': {'label': 'Company', 'type': 'text', 'required': True}, 'audience': {'label': 'Audience', 'type': 'text'}, 'problem': {'label': 'Problem', 'type': 'textarea', 'required': True}, 'solution': {'label': 'Solution', 'type': 'textarea', 'required': True}, 'market': {'label': 'Market', 'type': 'textarea'}, 'traction': {'label': 'Traction', 'type': 'textarea'}, 'ask': {'label': 'Ask', 'type': 'text'}, 'created': {'label': 'Created', 'type': 'date'}}}}, 'stats': [{'label': 'Decks created', 'sql': 'SELECT COUNT(*) FROM decks'}]}

def create(db_path=None):
    app = _create_app(SPEC, db_path=db_path)
    @app.route("/generate", methods=["GET", "POST"])
    def generate():
        fields = [
            ("company", "Company name", "text"), ("audience", "Audience", "text"),
            ("problem", "Problem", "textarea"), ("solution", "Solution", "textarea"),
            ("market", "Market", "textarea"), ("traction", "Traction", "textarea"),
            ("ask", "The ask", "text"),
        ]
        if request.method == "POST":
            data = {k: request.form.get(k, "").strip() for k, _, _ in fields}
            if not data["company"] or not data["problem"] or not data["solution"]:
                flash("Company, problem and solution are required.", "error")
            else:
                data["created"] = kit.today_iso()
                insert("decks", data)
                row = one("SELECT id FROM decks ORDER BY id DESC LIMIT 1")
                flash("Deck generated.", "success")
                return redirect("/decks/%s" % row["id"])
        controls = []
        for name, label, kind in fields:
            controls.append(kit.field_html(name, {"label": label, "type": kind}, "", SPEC))
        body = "<form method='post'><div class='card'>%s<div style='margin-top:16px'>" \
               "<button class='btn' type='submit'>Generate deck</button></div></div></form>" % "".join(controls)
        return page("Generate a deck", body, "Everything runs locally. Add OPENAI_API_KEY only if you want an optional polish step.")


    @app.route("/decks/<int:rid>")
    def deck_detail(rid):
        row = get_row("decks", rid)
        if not row:
            return page("Not found", "<p>Deck not found.</p>"), 404
        deck = dict(row)
        slides = build_slides(deck)
        body = "<div class='toolbar'><a class='btn ghost' href='/decks/%s.md'>Download Markdown</a> " \
               "<a class='btn' href='/generate'>New deck</a></div>" % rid
        for heading, bullets in slides:
            body += "<div class='slide'><h3>%s</h3><ul>%s</ul></div>" % (
                kit.esc(heading), "".join("<li>%s</li>" % kit.esc(b) for b in bullets))
        return page(deck["company"], body, "Seven slides, generated from the brief.")


    @app.route("/decks/<int:rid>.md")
    def deck_md(rid):
        row = get_row("decks", rid)
        if not row:
            return "Not found", 404
        return Response(deck_markdown(dict(row)), mimetype="text/markdown")
    return app

app = create()

if __name__ == "__main__":
    app.run(debug=True)
