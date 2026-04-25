"""Flask web dashboard for agent analytics and control."""

from flask import Flask, render_template, jsonify, request


def create_app(db=None):
    app = Flask(__name__)

    @app.route("/")
    def overview():
        stats = db.get_stats() if db else {}
        daily = db.get_daily_volume(days=30) if db else []
        return render_template(
            "dashboard.html",
            stats=stats,
            daily_volume=daily
        )

    @app.route("/api/stats")
    def api_stats():
        stats = db.get_stats() if db else {}
        return jsonify(stats)

    @app.route("/api/leads")
    def api_leads():
        status = request.args.get("status")
        limit = int(request.args.get("limit", 50))
        leads = db.get_recent_leads(limit=limit, status=status) if db else []
        return jsonify(leads)

    @app.route("/api/daily_volume")
    def api_daily_volume():
        days = int(request.args.get("days", 30))
        data = db.get_daily_volume(days=days) if db else []
        return jsonify(data)

    @app.route("/api/research/run", methods=["POST"])
    def api_run_research():
        from agent.research_module import ResearchModule
        topics = request.json.get("topics", ["CRM", "SaaS", "outbound sales"])
        results = {}
        try:
            results = ResearchModule(llm_engine=None, analytics_db=db).run_full_research(topics)
        except Exception as e:
            return jsonify({"error": str(e)}), 500
        return jsonify(results)

    @app.route("/api/agent/control", methods=["POST"])
    def api_agent_control():
        action = request.json.get("action")
        if db:
            db.set_agent_state("control_signal", action)
        return jsonify({"ok": True, "action": action})

    @app.route("/settings")
    def settings():
        return render_template("settings.html")

    @app.route("/leads")
    def leads():
        return render_template("dashboard.html")

    @app.route("/research")
    def research():
        return render_template("dashboard.html")

    return app


def run_dashboard(db, host: str = "127.0.0.1", port: int = 5000):
    app = create_app(db)
    app.run(host=host, port=port, debug=False)
