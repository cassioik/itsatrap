/**
 * 🪤 itsatrap.click - Link Checker Frontend
 */

// Configuração
const CONFIG = {
    // URL da API (dev local ou produção)
    API_URL: window.location.hostname === 'localhost' 
        ? 'http://localhost:8000' 
        : 'https://api.itsatrap.click',
    
    // Mapeamento de vereditos
    VERDICTS: {
        safe: { emoji: '✅', text: 'Seguro', class: 'safe' },
        suspect: { emoji: '⚠️', text: 'Suspeito', class: 'suspect' },
        dangerous: { emoji: '❌', text: 'Perigoso', class: 'dangerous' }
    },
    
    // Nomes amigáveis para os checks
    CHECK_NAMES: {
        https: 'HTTPS',
        shortener: 'Encurtador',
        suspicious_tld: 'TLD Suspeito',
        suspicious_keywords: 'Palavras Suspeitas',
        domain_length: 'Tamanho do Domínio',
        punycode: 'Punycode/Unicode',
        ip_address: 'Endereço IP',
        suspicious_port: 'Porta Suspeita',
        at_symbol: 'Símbolo @',
        subdomains: 'Subdomínios',
        dns: 'Resolução DNS',
        redirects: 'Redirects',
        final_url: 'URL Final',
        validation: 'Validação'
    }
};

// Elementos do DOM
const elements = {
    form: document.getElementById('check-form'),
    urlInput: document.getElementById('url-input'),
    checkBtn: document.getElementById('check-btn'),
    btnText: document.querySelector('.btn-text'),
    btnLoading: document.querySelector('.btn-loading'),
    result: document.getElementById('result'),
    error: document.getElementById('error'),
    errorMessage: document.getElementById('error-message'),
    scoreRing: document.getElementById('score-ring'),
    scoreCircle: document.getElementById('score-circle'),
    scoreNumber: document.getElementById('score-number'),
    verdictEmoji: document.getElementById('verdict-emoji'),
    verdictText: document.getElementById('verdict-text'),
    inputUrl: document.getElementById('input-url'),
    finalUrl: document.getElementById('final-url'),
    finalUrlContainer: document.getElementById('final-url-container'),
    checksList: document.getElementById('checks-list')
};

/**
 * Inicializa a aplicação
 */
function init() {
    elements.form.addEventListener('submit', handleSubmit);
    elements.urlInput.addEventListener('input', clearError);
    
    // Foco inicial no input
    elements.urlInput.focus();
    
    // Verifica se há URL na query string
    const params = new URLSearchParams(window.location.search);
    const urlParam = params.get('url');
    if (urlParam) {
        elements.urlInput.value = urlParam;
        checkUrl(urlParam);
    }
}

/**
 * Limpa mensagem de erro
 */
function clearError() {
    elements.error.hidden = true;
}

/**
 * Define estado de loading
 */
function setLoading(isLoading) {
    elements.checkBtn.disabled = isLoading;
    elements.btnText.hidden = isLoading;
    elements.btnLoading.hidden = !isLoading;
    elements.urlInput.disabled = isLoading;
}

/**
 * Exibe erro
 */
function showError(message) {
    elements.result.hidden = true;
    elements.error.hidden = false;
    elements.errorMessage.textContent = message;
}

/**
 * Handler do submit do formulário
 */
async function handleSubmit(event) {
    event.preventDefault();
    
    const url = elements.urlInput.value.trim();
    if (!url) {
        showError('Por favor, insira uma URL para verificar.');
        return;
    }
    
    await checkUrl(url);
}

/**
 * Verifica uma URL
 */
async function checkUrl(url) {
    setLoading(true);
    clearError();
    elements.result.hidden = true;
    
    try {
        const response = await fetch(`${CONFIG.API_URL}/check`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ url })
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.error || `Erro HTTP ${response.status}`);
        }
        
        const data = await response.json();
        displayResult(data);
        
    } catch (error) {
        console.error('Erro ao verificar URL:', error);
        
        if (error.message.includes('Failed to fetch')) {
            showError('Não foi possível conectar ao servidor. Verifique sua conexão.');
        } else {
            showError(error.message || 'Erro ao verificar URL. Tente novamente.');
        }
    } finally {
        setLoading(false);
    }
}

/**
 * Exibe o resultado da verificação
 */
function displayResult(data) {
    const { input_url, final_url, risk_score, verdict, checks } = data;
    const verdictConfig = CONFIG.VERDICTS[verdict] || CONFIG.VERDICTS.suspect;
    
    // Atualiza classes do resultado
    elements.result.className = `result ${verdictConfig.class}`;
    elements.scoreRing.className = `score-ring ${verdictConfig.class}`;
    
    // Anima o score
    animateScore(risk_score);
    
    // Atualiza veredito
    elements.verdictEmoji.textContent = verdictConfig.emoji;
    elements.verdictText.textContent = verdictConfig.text;
    
    // Atualiza URLs
    elements.inputUrl.textContent = input_url;
    
    if (final_url && final_url !== input_url) {
        elements.finalUrl.textContent = final_url;
        elements.finalUrlContainer.hidden = false;
    } else {
        elements.finalUrlContainer.hidden = true;
    }
    
    // Renderiza checks
    renderChecks(checks);
    
    // Mostra resultado
    elements.result.hidden = false;
    
    // Scroll para o resultado
    elements.result.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/**
 * Anima o score de 0 até o valor final
 */
function animateScore(targetScore) {
    const duration = 1000;
    const start = performance.now();
    const circumference = 283; // 2 * PI * 45 (raio do círculo)
    
    function update(currentTime) {
        const elapsed = currentTime - start;
        const progress = Math.min(elapsed / duration, 1);
        
        // Easing (ease-out)
        const eased = 1 - Math.pow(1 - progress, 3);
        const currentScore = Math.round(targetScore * eased);
        
        // Atualiza número
        elements.scoreNumber.textContent = currentScore;
        
        // Atualiza círculo (inverte porque maior score = mais preenchido)
        const offset = circumference - (circumference * currentScore / 100);
        elements.scoreCircle.style.strokeDashoffset = offset;
        
        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }
    
    requestAnimationFrame(update);
}

/**
 * Renderiza a lista de checks
 */
function renderChecks(checks) {
    elements.checksList.innerHTML = '';
    
    // Ordena: primeiro os que falharam (mais risco), depois os OK
    const sortedChecks = [...checks].sort((a, b) => {
        if (a.ok === b.ok) return b.risk - a.risk;
        return a.ok ? 1 : -1;
    });
    
    for (const check of sortedChecks) {
        const li = document.createElement('li');
        li.className = 'check-item';
        
        const icon = check.ok ? '✓' : '✗';
        const iconClass = check.ok ? 'ok' : 'fail';
        const name = CONFIG.CHECK_NAMES[check.name] || check.name;
        const riskClass = check.risk >= 20 ? 'high' : check.risk >= 10 ? 'medium' : '';
        
        li.innerHTML = `
            <span class="check-icon ${iconClass}">${icon}</span>
            <div class="check-content">
                <div class="check-name">${escapeHtml(name)}</div>
                <div class="check-details">${escapeHtml(check.details)}</div>
            </div>
            ${check.risk > 0 ? `<span class="check-risk ${riskClass}">+${check.risk}</span>` : ''}
        `;
        
        elements.checksList.appendChild(li);
    }
}

/**
 * Escapa HTML para prevenir XSS
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Inicializa quando o DOM estiver pronto
document.addEventListener('DOMContentLoaded', init);
