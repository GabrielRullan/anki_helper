import urllib.request
import json
import sys
import os

sys.stdout.reconfigure(encoding='utf-8')

ANKICONNECT_URL = 'http://127.0.0.1:8765'

def request_anki(action, **params):
    payload = {"action": action, "version": 6}
    if params: payload["params"] = params
    req = urllib.request.Request(
        ANKICONNECT_URL,
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        res = json.loads(r.read().decode('utf-8'))
        if res.get('error'): raise RuntimeError(f"AnkiConnect error on {action}: {res['error']}")
        return res.get('result')

MODEL_NAME = "Chinese Word"

# 1. Backup current templates and styling
print(f"1. Backing up original '{MODEL_NAME}' templates and styling...")
orig_tmpls = request_anki('modelTemplates', modelName=MODEL_NAME)
orig_styling = request_anki('modelStyling', modelName=MODEL_NAME)

backup_path = "data/anki_chinese_word_backup.json"
with open(backup_path, 'w', encoding='utf-8') as f:
    json.dump({'templates': orig_tmpls, 'styling': orig_styling}, f, ensure_ascii=False, indent=2)
print(f"   ✓ Backup saved to {backup_path}")

# 2. Prepare new Back template
new_back_template = """<div class="flashcard-container">
    <!-- CABECERA -->
    <div class="top-center-section">
        <div class="main-word">{{Word}}</div>
        <div class="main-sentence-zh">{{Sentence}}</div>        
        <div class="main-sentence-en">{{Translated Sentence}}</div>
        <div class="audio-row">
            {{Sentence Audio}}
            {{Word Audio}}
        </div>
    </div>

    <hr class="divider" />

    <!-- CUERPO DE 2 COLUMNAS (Imagen a la izquierda, Definición a la derecha) -->
    <div class="two-column-body {{^Images}}no-image{{/Images}}">
        <!-- Columna Izquierda: Imagen -->
        {{#Images}}
        <div class="col-right">
            <div class="image-container">
                {{Images}}
            </div>
        </div>
        {{/Images}}

        <!-- Columna Derecha: Definición + Caracteres -->
        <div class="col-left">
            {{#Definitions}}
            <div class="info-card">
                <div class="info-card-header">📖 DEFINICIÓN</div>
                <div class="definition-content">{{Definitions}}</div>
            </div>
            {{/Definitions}}

            {{#Characters}}
            <div class="info-card">
                <div class="info-card-header">🧩 CARACTERES</div>
                <div class="characters-content">{{Characters}}</div>
            </div>
            {{/Characters}}
        </div>
    </div>

    <!-- NOTAS Y CONTEXTO (Abajo a ancho completo) -->
    {{#Notes}}
    <div class="notes-full-card">
        <div class="notes-header">💡 NOTAS &amp; CONTEXTO</div>
        <div class="notes-body">{{Notes}}</div>
    </div>
    {{/Notes}}
</div>"""

# Keep Front template as is
front_template = orig_tmpls['Basic']['Front']

# 3. Prepare new CSS
css_addition = """
/* ========================================================
   DISEÑO EN 2 COLUMNAS (CHINESE WORDS)
   ======================================================== */
.two-column-body {
    display: flex;
    flex-direction: row;
    align-items: stretch;
    gap: 16px;
    margin-bottom: 14px;
}

.col-left {
    flex: 1.15;
    display: flex;
    flex-direction: column;
    gap: 10px;
    min-width: 0;
}

.col-right {
    flex: 0.85;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    min-width: 0;
}

.two-column-body.no-image .col-left {
    flex: 1;
}

/* Tarjetas internas oscuras con borde sutil */
.info-card {
    background-color: #262648;
    border: 1px solid #383866;
    border-radius: 10px;
    padding: 10px 14px;
    text-align: left;
}

.info-card-header {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    color: #93c5fd;
    margin-bottom: 4px;
}

.definition-content {
    font-size: 25px;
    color: #e2e8f0;
    line-height: 1.45;
}

.definition-content p {
    margin: 2px 0;
}

/* Chips para caracteres interactivos */
.characters-content a {
    display: inline-block;
    background: #333264;
    color: #bfdbfe;
    border: 1px solid #4f46e5;
    padding: 3px 9px;
    margin: 2px 3px;
    border-radius: 6px;
    text-decoration: none;
    font-weight: 600;
    font-size: 14px;
}

.characters-content a:hover {
    background: #4338ca;
    color: #ffffff;
}

/* Contenedor de la ilustración */
.col-right .image-container {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #17172e;
    border-radius: 10px;
    border: 1px solid #383866;
    overflow: hidden;
    padding: 4px;
    box-sizing: border-box;
}

.col-right .image-container img {
    max-width: 100%;
    max-height: 200px;
    border-radius: 6px;
    object-fit: contain;
}

/* Bloque inferior de Notas */
.notes-full-card {
    background-color: #272147;
    border: 1px solid #433678;
    border-radius: 10px;
    padding: 12px 16px;
    text-align: left;
}

.notes-full-card .notes-header {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.8px;
    color: #c4b5fd;
    text-transform: uppercase;
    margin-bottom: 6px;
}

.notes-full-card .notes-body {
    font-size: 13.5px;
    color: #e2e8f0;
    line-height: 1.5;
}

/* Adaptación a pantallas estrechas / móvil */
@media (max-width: 580px) {
    .two-column-body {
        flex-direction: column;
        gap: 12px;
    }
    .col-right .image-container img {
        max-height: 180px;
    }
}
"""

new_css = orig_styling['css']
if 'DISEÑO EN 2 COLUMNAS (CHINESE WORDS)' not in new_css:
    new_css += "\n" + css_addition

# 4. Apply template update
print(f"2. Updating model templates for '{MODEL_NAME}'...")
request_anki('updateModelTemplates', model={
    'name': MODEL_NAME,
    'templates': {
        'Basic': {
            'Front': front_template,
            'Back': new_back_template
        }
    }
})
print("   ✓ Templates updated.")

# 5. Apply styling update
print(f"3. Updating model styling for '{MODEL_NAME}'...")
request_anki('updateModelStyling', model={
    'name': MODEL_NAME,
    'css': new_css
})
print("   ✓ Styling updated.")

print("\nFinished! Chinese Word model has been updated to 2-column layout.")
