from flask import Flask, render_template, request, jsonify
from .core import get_vault, set_var, delete_var, diff_envs, use_env
import os

def run_ui(password, port):
    app = Flask(__name__)
    app.config['VAULT_PASSWORD'] = password
    
    template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'templates'))
    app.template_folder = template_dir
    app.static_folder = template_dir

    @app.route('/')
    def index():
        pw = app.config['VAULT_PASSWORD']
        try:
            vault = get_vault(pw)
        except Exception as e:
            return f"Error decrypting vault: {e}", 403
        return render_template('index.html', vault=vault)

    @app.route('/api/vault')
    def api_vault():
        pw = app.config['VAULT_PASSWORD']
        return jsonify(get_vault(pw))

    @app.route('/api/set', methods=['POST'])
    def api_set():
        pw = app.config['VAULT_PASSWORD']
        data = request.json
        set_var(pw, data['key'], data['value'])
        return jsonify({"success": True})

    @app.route('/api/delete', methods=['POST'])
    def api_delete():
        pw = app.config['VAULT_PASSWORD']
        data = request.json
        delete_var(pw, data['key'])
        return jsonify({"success": True})

    @app.route('/api/use', methods=['POST'])
    def api_use():
        pw = app.config['VAULT_PASSWORD']
        data = request.json
        use_env(pw, data['env'])
        return jsonify({"success": True})

    @app.route('/api/diff', methods=['GET'])
    def api_diff():
        pw = app.config['VAULT_PASSWORD']
        env1 = request.args.get('env1')
        env2 = request.args.get('env2')
        diffs = diff_envs(pw, env1, env2)
        return jsonify(diffs)
    
    print(f"Starting UI on http://localhost:{port}")
    app.run(port=port, debug=False)
