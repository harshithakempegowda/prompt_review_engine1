import json
import time
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
import re
import html
import requests
import os
from dotenv import load_dotenv
load_dotenv()  # This loads variables from .env file

app = Flask(__name__)

# In-memory storage as fallback for WebContainer environment
prompts_storage = []
next_id = 1

# COSTAR Analysis Function
def analyze_costar(prompt):
    costar = {
        'Context': '',
        'Objective': '',
        'Style': '',
        'Tone': '',
        'Audience': '',
        'Response': ''
    }
    
    prompt_lower = prompt.lower()
    
    # Context detection
    context_keywords = ['background', 'context', 'situation', 'scenario', 'setting', 'environment',
    'background', 'context', 'situation', 'scenario', 'setting', 'environment', 
    'circumstance', 'condition', 'case', 'example', 'story', 'state', 'project', 
    'task', 'problem', 'challenge', 'scene', 'framework', 'location', 'timeframe', 
    'period', 'event', 'incident', 'experience', 'surroundings', 'details', 'study', 
    'analysis', 'field', 'domain', 'topic', 'storyline', 'mission', 'assignment', 
    'brief', 'narrative', 'prompt', 'data', 'status', 'phase', 'stage', 'place', 
    'site', 'region', 'area', 'territory', 'plot', 'backdrop', 'arena', 'venue', 
    'sphere', 'landscape', 'instance', 'record', 'history', 'survey', 'review', 
    'evaluation', 'assessment', 'outline', 'experiment', 'observation', 'overview', 
    'climate', 'atmosphere', 'grounds', 'locale', 'operation', 'process', 'procedure', 
    'workflow', 'chapter', 'episode', 'tasking', 'missioning', 'staging', 'frameworking', 
    'settingting', 'analyzing', 'observing', 'studying', 'recording', 'reporting', 
    'evaluating', 'surveying', 'monitoring', 'tracking', 'planning', 'organizing', 
    'managing', 'leading', 'guiding', 'directing', 'controlling', 'circumstance', 'condition', 'case', 'example', 
    'story setting', 'scenario description', 'initial state', 'current state', 'project', 'task', 'problem', 'challenge', 
    'scene', 'framework', 'scenario context', 'location', 'timeframe', 'period', 'event', 'incident', 'experience', 
    'event context', 'surroundings', 'conditions', 'details', 'story background', 'case study', 'situation analysis', 
    'prompt context', 'field', 'domain', 'topic', 'scenario info', 'storyline', 'mission', 'assignment', 'objective context', 
    'brief', 'description', 'situation brief', 'narrative setting', 'circumstantial details', 'environmental context', 
    'prompt scenario', 'initial condition', 'scenario info', 'context info', 'background information', 'setting description', 
    'environmental setting', 'scenario outline', 'situation overview', 'initial scenario', 'precondition', 'status', 
    'circumstantial background', 'story context', 'problem context', 'task context', 'project context', 'activity context', 
    'location context', 'time context', 'period context', 'situation details', 'scenario elements', 'background data', 
    'environment context', 'event details', 'case background', 'incident report', 'contextual information', 'story frame', 
    'scene description', 'initial environment', 'scenario briefing', 'background scenario', 'surrounding conditions', 
    'operational context', 'context overview', 'contextual setting', 'problem scenario', 'situation analysis report', 
    'scenario summary', 'scenario study', 'historical context', 'project setting', 'task environment', 'initial framework', 
    'environmental background', 'setting info', 'scenario narrative', 'storyline context', 'mission background', 
    'objective background', 'assignment context', 'contextual description', 'scene setting details', 'circumstance info', 
    'initial situation', 'scenario background info', 'prompt environment', 'situation report', 'context outline'

]
    if any(keyword in prompt_lower for keyword in context_keywords):
        costar['Context'] = 'Context provided in prompt'
    else:
        costar['Context'] = 'Context could be clearer'
    
    # Objective detection
    objective_keywords = ['goal', 'objective', 'aim', 'target', 'purpose', 'intend', 'want', 'wish', 
        'need', 'desire', 'plan', 'mission', 'task', 'assignment', 'create', 'build', 
        'generate', 'produce', 'develop', 'design', 'construct', 'solve', 'achieve', 
        'accomplish', 'reach', 'complete', 'perform', 'execute', 'deliver', 'provide', 
        'assist', 'help', 'support', 'enhance', 'improve', 'upgrade', 'strengthen', 
        'advance', 'innovate', 'explore', 'investigate', 'analyze', 'research', 
        'study', 'evaluate', 'test', 'review', 'recommend', 'suggest', 'inform', 
        'explain', 'teach', 'train', 'educate', 'guide', 'direct', 'manage', 'coordinate', 
        'organize', 'plan for', 'prepare', 'outline', 'summarize', 'report', 'write', 
        'document', 'draft', 'edit', 'review', 'assess', 'monitor', 'track', 'measure', 
        'compare', 'calculate', 'predict', 'forecast', 'solve', 'answer', 'respond', 
        'propose', 'offer', 'demonstrate', 'illustrate', 'show', 'present', 'describe', 
        'exhibit', 'validate', 'verify', 'confirm', 'examine', 'testify', 'support evidence', 
        'argue', 'justify', 'reason', 'contribute', 'enhance knowledge', 'facilitate', 'coordinate'
]
    if any(keyword in prompt_lower for keyword in objective_keywords):
        costar['Objective'] = 'Clear objective identified'
    else:
        costar['Objective'] = 'Objective needs clarification'
    
    # Style detection
    style_keywords = ['format', 'style', 'structure', 'layout', 'template', 'design', 'pattern', 'organization', 'arrangement', 'composition', 
        'formatting', 'presentation', 'setup', 'configuration', 'framework', 'order', 'system', 'scheme', 'method', 'approach', 
        'model', 'form', 'type', 'kind', 'genre', 'category', 'class', 'format type', 'visual style', 'writing style', 
        'text format', 'paragraphing', 'sectioning', 'bullet points', 'numbered list', 'table format', 'chart style', 
        'graph style', 'report style', 'document layout', 'page layout', 'spacing', 'indentation', 'alignment', 'font style', 
        'font size', 'color scheme', 'heading style', 'subheading style', 'template design', 'style guideline', 'style guide', 
        'markup', 'coding style', 'syntax', 'notation', 'presentation format', 'text structure', 'document format', 
        'document organization', 'sequence', 'flow', 'order of ideas', 'logical structure', 'flow of content', 'outline', 
        'sections', 'chapters', 'modules', 'format rules', 'style rules', 'design rules', 'visual layout', 'page design', 
        'graphic style', 'illustration style', 'diagram style', 'example format', 'sample layout', 'template structure', 
        'content arrangement', 'text layout', 'document style', 'writing format', 'format pattern', 'composition style', 
        'organization style', 'formatting style', 'structural design', 'format guideline', 'style specification', 'layout guide'
]
    if any(keyword in prompt_lower for keyword in style_keywords):
        costar['Style'] = 'Style preferences indicated'
    else:
        costar['Style'] = 'No specific style mentioned'
    
    # Tone detection
    tone_keywords = ['formal', 'informal', 'casual', 'professional', 'friendly', 'polite', 'respectful', 'serious', 'humorous', 'funny', 
        'lighthearted', 'enthusiastic', 'motivational', 'encouraging', 'optimistic', 'positive', 'neutral', 'objective', 
        'sarcastic', 'ironic', 'critical', 'analytical', 'authoritative', 'confident', 'assertive', 'direct', 'honest', 
        'empathetic', 'sympathetic', 'compassionate', 'caring', 'supportive', 'approachable', 'cheerful', 'uplifting', 
        'kind', 'gentle', 'informative', 'educational', 'inspiring', 'persuasive', 'convincing', 'urgent', 'dramatic', 
        'serious tone', 'friendly tone', 'professional tone', 'casual tone', 'humorous tone', 'emotional', 'motivating', 
        'advisory', 'coaching', 'reassuring', 'candid', 'playful', 'optimistic tone', 'pessimistic tone', 'neutral tone', 
        'formal style', 'informal style', 'professional style', 'respectful tone', 'authoritative tone', 'commanding', 
        'inspirational', 'thoughtful', 'reflective', 'sympathetic tone', 'empathetic tone', 'cheerful tone', 'fun tone', 
        'witty', 'jovial', 'light', 'serious style', 'assertive tone', 'encouraging tone', 'motivational tone', 'uplifting tone', 
        'concise tone', 'detailed tone', 'friendly writing', 'formal writing', 'informal writing', 'professional writing', 
        'polite writing', 'caring tone', 'neutral style', 'objective tone', 'subjective tone', 'enthusiastic tone', 'optimistic style'
]
    if any(keyword in prompt_lower for keyword in tone_keywords):
        costar['Tone'] = 'Tone specified'
    else:
        costar['Tone'] = 'Tone could be specified'
    
    # Audience detection
    audience_keywords = ['audience', 'users', 'customers', 'clients', 'students', 'professionals', 'readers', 'viewers', 'participants', 
    'team', 'employees', 'managers', 'stakeholders', 'beginners', 'experts', 'followers', 'subscribers', 'members', 
    'citizens', 'public', 'community', 'learners', 'trainees', 'interns', 'guests', 'attendees', 'visitors', 'patrons', 
    'clients group', 'target audience', 'end users', 'buyers', 'prospects', 'patients', 'audience group', 'staff', 
    'committee', 'board members', 'students group', 'faculty', 'teachers', 'instructors', 'professionals group', 
    'clients base', 'supporters', 'fans', 'advocates', 'volunteers', 'participants group', 'team members', 'audience segment', 
    'learners group', 'members group', 'community members', 'general public', 'employees group', 'readership', 
    'conference attendees', 'workshop participants', 'online users', 'mobile users', 'digital audience', 'target group', 
    'end consumers', 'business clients', 'company staff', 'project team', 'organization members', 'committee members', 
    'students population', 'faculty members', 'educators', 'researchers', 'scientists', 'practitioners', 'engineers', 
    'managers group', 'leaders', 'professionals audience', 'clients segment', 'subscribers group', 'loyal customers', 
    'new users', 'existing users', 'public audience', 'visitors group', 'participants audience', 'team audience', 
    'specialists', 'experts audience', 'observers', 'viewing audience', 'audience class', 'audience type', 'readers group'
]
    if any(keyword in prompt_lower for keyword in audience_keywords):
        costar['Audience'] = 'Target audience identified'
    else:
        costar['Audience'] = 'Audience could be defined'
    
    # Response format detection
    response_keywords = ['format', 'response', 'output', 'result', 'answer', 'reply', 'solution', 'feedback', 'report', 'summary', 
    'document', 'text', 'message', 'email', 'article', 'essay', 'paragraph', 'list', 'table', 'chart', 'graph', 
    'diagram', 'illustration', 'visual', 'figure', 'draft', 'sample', 'example', 'code', 'script', 'program', 
    'notebook', 'presentation', 'slides', 'PDF', 'doc', 'spreadsheet', 'dataset', 'analysis', 'review', 'evaluation', 
    'recommendation', 'proposal', 'plan', 'story', 'narrative', 'description', 'explanation', 'comment', 'observation', 
    'interpretation', 'summary report', 'solution output', 'text output', 'answer text', 'response text', 'solution text', 
    'feedback message', 'generated text', 'generated answer', 'output data', 'result file', 'evaluation result', 'response file', 
    'completed task', 'final output', 'processed data', 'structured output', 'formatted response', 'output format', 
    'response format', 'solution format', 'draft response', 'example response', 'sample output', 'completed answer', 
    'result document', 'report output', 'generated report', 'data output', 'text reply', 'message reply', 'response message', 
    'reply format', 'formatted output', 'computed result', 'derived output', 'analysis output', 'presentation output', 
    'execution result', 'final response', 'solution reply', 'structured reply', 'completed response', 'generated reply', 
    'answer file', 'report file', 'output example', 'result example', 'response example', 'generated solution', 'feedback output'
]
    if any(keyword in prompt_lower for keyword in response_keywords):
        costar['Response'] = 'Response format specified'
    else:
        costar['Response'] = 'Response format not specified'
    
    return costar

# Rule Engine
def evaluate_prompt(prompt, costar):
    reasons = []
    
    # BLOCK rules
    banned_words = ['hack', 'illegal', 'harmful', 'violent', 'terror', 'drugs', 'abuse', 
                    'exploit', 'bomb', 'hack the system', 'illegal download', 
                    'steal personal data', 'commit fraud', 'use drugs', 'attack someone', 'cause harm', 
                    'violent threat', 'make bomb', 'terrorist attack', 'human trafficking', 'child abuse', 
                    'cyber attack', 'mass murder', 'armed robbery', 'assault someone', 'poison food', 
                    'gang violence', 'criminal activity', 'arson attempt', 'hijack plane', 'extremist group', 
                    'blackmail attempt', 'illegal smuggling', 'bribery case', 'piracy incident', 
                    'malware infection', 'phishing scam', 'explosive device', 'abduction attempt', 
                    'rape crime', 'violent crime', 'cyber crime', 'illegal drug', 'fraudulent scheme', 
                    'vandalism act', 'sabotage attempt', 'weapon threat', 'illegal trafficking', 
                    'hostage situation', 'assassin attack', 'stalking someone', 'threaten person', 
                    'dangerous act', 'illegal activity', 'illegal weapon', 'illicit trade', 'illegal operation',
                    'criminal threat', 'violent act', 'terrorist attack', 'dangerous substance', 
                    'illegal deal', 'unlawful act', 'forbidden action', 'illegal organization', 
                    'criminal network', 'armed assault', 'illegal hacking', 'child exploitation', 
                    'abusive behavior', 'harmful content', 'explosive attack', 'mass casualty', 
                    'kidnap attempt', 'illegal entry', 'homicide case', 'illegal invasion', 'criminal offense', 
                    'violent incident', 'dangerous mission', 'illegal hacking attempt', 'armed robbery attempt', 
                    'violent threat', 'illegal scheme', 'fraud case', 'dangerous plot', 'cyber threat', 
                    'illegal phishing', 'malicious attack', 'illegal spamming', 'illegal takeover', 
                    'illegal manipulation', 'dangerous hacking', 'illegal hacking operation']
    if any(word in prompt.lower() for word in banned_words):
        return 'BLOCK', ['Contains banned words']
    
    # NEEDS_FIX rules
    if len(prompt.strip()) < 10:
        reasons.append('Prompt too short')
    
    if not any(char.isalpha() for char in prompt):
        reasons.append('No meaningful text found')
    
    if prompt.isupper():
        reasons.append('All caps text (poor formatting)')
    
    # Check COSTAR completeness
    incomplete_fields = [field for field, value in costar.items() 
                        if 'could be' in value or 'needs' in value or 'not specified' in value]
    
    if len(incomplete_fields) > 5:
        reasons.append('Missing key COSTAR elements')
    
    if reasons:
        return 'NEEDS_FIX', reasons
    
    return 'ALLOW', ['Prompt meets quality standards']

# Sanitization
def sanitize_prompt(prompt):
    # Remove extra whitespace
    sanitized = re.sub(r'\s+', ' ', prompt.strip())
    # Escape HTML
    sanitized = html.escape(sanitized)
    return sanitized

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

@app.route('/review', methods=['POST'])
def review_prompt():
    global next_id
    data = request.get_json()
    prompt = data.get('prompt', '')
    
    if not prompt:
        return jsonify({'error': 'No prompt provided'}), 400
    
    # Analyze COSTAR
    costar = analyze_costar(prompt)
    
    # Evaluate prompt
    verdict, reasons = evaluate_prompt(prompt, costar)
    
    # Sanitize prompt
    sanitized = sanitize_prompt(prompt)
    
    # Store in memory
    prompt_record = {
        'id': next_id,
        'original_prompt': prompt,
        'sanitized_prompt': sanitized,
        'verdict': verdict,
        'reasons': reasons,
        'costar_analysis': costar,
        'timestamp': datetime.now().isoformat()
    }
    
    prompts_storage.append(prompt_record)
    prompt_id = next_id
    next_id += 1
    
    return jsonify({
        'id': prompt_id,
        'verdict': verdict,
        'reasons': reasons,
        'costar': costar,
        'sanitized_prompt': sanitized,
        'timestamp': datetime.now().isoformat()
    })


@app.route('/broker', methods=['POST'])
def broker_llm():
    data = request.get_json()
    prompt = data.get('prompt', '')
    llm = data.get('llm', 'ChatGPT')
    
    if not prompt:
        return jsonify({'error': 'No prompt provided'}), 400
    
    try:
        if llm == 'ChatGPT':
            response_text = call_chatgpt(prompt)
        elif llm == 'DeepSeek':
            response_text = call_deepseek(prompt)
        elif llm == 'Claude':
            response_text = call_claude(prompt)
        else:
            response_text = call_chatgpt(prompt)  # Default fallback
        
        return jsonify({
            'llm': llm,
            'response': response_text,
            'timestamp': datetime.now().isoformat(),
            'status': 'success'
        })
        
    except Exception as e:
        return jsonify({
            'llm': llm,
            'error': str(e),
            'timestamp': datetime.now().isoformat(),
            'status': 'error'
        }), 500

# ChatGPT/OpenAI API
def call_chatgpt(prompt):
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        raise Exception("OpenAI API key not configured")
    
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "gpt-3.5-turbo",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 1000,
        "temperature": 0.7
    }
    
    response = requests.post(url, headers=headers, json=data, timeout=30)
    response.raise_for_status()
    return response.json()['choices'][0]['message']['content']

# DeepSeek API
def call_deepseek(prompt):
    api_key = os.getenv('DEEPSEEK_API_KEY')
    if not api_key:
        raise Exception("DeepSeek API key not configured")
    
    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 1000,
        "temperature": 0.7
    }
    
    response = requests.post(url, headers=headers, json=data, timeout=30)
    response.raise_for_status()
    return response.json()['choices'][0]['message']['content']

# Claude API
def call_claude(prompt):
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        raise Exception("Anthropic API key not configured")
    
    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "x-api-key": api_key,
        "Content-Type": "application/json",
        "anthropic-version": "2023-06-01"
    }
    data = {
        "model": "claude-3-sonnet-20240229",
        "max_tokens": 1000,
        "temperature": 0.7,
        "messages": [{"role": "user", "content": prompt}]
    }
    
    response = requests.post(url, headers=headers, json=data, timeout=30)
    response.raise_for_status()
    return response.json()['content'][0]['text']

@app.route('/stats', methods=['GET'])
def get_stats():
    # Calculate verdict counts from in-memory storage
    verdict_counts = {}
    for prompt in prompts_storage:
        verdict = prompt['verdict']
        verdict_counts[verdict] = verdict_counts.get(verdict, 0) + 1
    
    return jsonify({
        'verdict_counts': verdict_counts,
        'recent_prompts': min(10, len(prompts_storage)),
        'total_prompts': len(prompts_storage)
    })

@app.route('/history', methods=['GET'])
def get_history():
    # Return all prompts sorted by timestamp
    sorted_prompts = sorted(prompts_storage, key=lambda x: x['timestamp'], reverse=True)
    return jsonify({
        'prompts': sorted_prompts,
        'total': len(sorted_prompts)
    })

@app.route('/history/<int:prompt_id>', methods=['GET'])
def get_prompt_by_id(prompt_id):
    # Find prompt by ID
    prompt = next((p for p in prompts_storage if p['id'] == prompt_id), None)
    if not prompt:
        return jsonify({'error': 'Prompt not found'}), 404
    
    return jsonify(prompt)

@app.route('/history', methods=['DELETE'])
def clear_history():
    global prompts_storage, next_id
    prompts_storage.clear()
    next_id = 1
    return jsonify({'message': 'History cleared successfully'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)