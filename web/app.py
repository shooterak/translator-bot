# Add to web/app.py

@app.route('/admin/<guild_id>')
def admin_panel(guild_id):
    """Full admin panel for a specific server"""
    settings = get_guild_settings(guild_id)
    custom_responses = get_all_custom_responses(guild_id)
    aliases = get_all_aliases(guild_id)
    
    return render_template('admin.html', 
        settings=settings, 
        responses=custom_responses, 
        aliases=aliases
    )

@app.route('/api/update_setting', methods=['POST'])
def api_update_setting():
    data = request.json
    guild_id = data.get('guild_id')
    key = data.get('key')
    value = data.get('value')
    
    if guild_id and key:
        update_guild_setting(guild_id, key, value)
        return jsonify({'success': True})
    return jsonify({'success': False})

@app.route('/api/toggle_feature', methods=['POST'])
def api_toggle_feature():
    data = request.json
    guild_id = data.get('guild_id')
    feature = data.get('feature')
    enabled = data.get('enabled')
    
    if guild_id and feature:
        set_feature_enabled(guild_id, feature, enabled)
        return jsonify({'success': True})
    return jsonify({'success': False})