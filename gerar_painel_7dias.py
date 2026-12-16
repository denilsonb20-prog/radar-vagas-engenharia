# -*- coding: utf-8 -*-
"""
Gera o painel_vagas_caruaru.html (e index.html para o GitHub Pages) com:
1. Apenas vagas de no máximo 7 dias (1 semana postada).
2. Ocultação automática e sincronização bidirecional de vagas já clicadas (localStorage + API + GitHub Pages).
3. Botão de "Candidatura Rápida por E-mail (1 Toque)" com carta personalizada e link público do PDF correspondente.
4. Monitoramento direto dos murais e bancos de talentos de grandes construtoras locais (CE & PE).
5. Compatibilidade total com Antigravity, Servidor Local e GitHub Pages (PWA instalável).
"""

import json
import os
import shutil
from gerador_bookmarklet import gerar_bookmarklet_codigo

BASE_DIR = r"c:\Users\Denil\Desktop\projeto\radar_vagas_caruaru"
ARTIFACT_DIR = r"C:\Users\Denil\.gemini\antigravity\brain\3e1c3540-4602-4d7d-b522-77c8dae96475"
VAGAS_JSON = os.path.join(BASE_DIR, "vagas_mapeadas.json")

bookmarklet_js_code = gerar_bookmarklet_codigo()
bookmarklet_json_inline = json.dumps(bookmarklet_js_code)

if not os.path.exists(VAGAS_JSON):
    dados = {"vagas": []}
else:
    with open(VAGAS_JSON, "r", encoding="utf-8") as f:
        dados = json.load(f)

vagas_raw = dados.get("vagas", [])
vagas_js = []

for idx, v in enumerate(vagas_raw, 1):
    dias = int(v.get("dias_atras", 3))
    if dias > 7:
        continue
    plat_raw = v.get("plataforma", "LinkedIn Vagas")
    if "Mural Construtora" in plat_raw or "Banco de Talentos" in plat_raw:
        plat = "Banco de Talentos (Construtora)"
    elif "Gupy" in plat_raw:
        plat = "Gupy"
    elif "Indeed" in plat_raw:
        plat = "Indeed"
    elif "Publicação" in plat_raw:
        plat = "Publicação LinkedIn"
    else:
        plat = "LinkedIn Vagas"

    cat_geo = v.get("categoria_geografica", "Remoto Brasil")
    if "Fortaleza" in cat_geo:
        reg = "fortaleza"
    elif "Caruaru" in cat_geo:
        reg = "caruaru"
    else:
        reg = "remoto"

    dt_pub = v.get("data_publicacao", "2026-11-05")
    try:
        partes = dt_pub[:10].split("-")
        dt_br = f"{partes[2]}/{partes[1]}/{partes[0]}"
    except Exception:
        dt_br = dt_pub

    rec_str = "Hoje" if dias == 0 else (f"Há 1 dia ({dt_br})" if dias == 1 else f"Há {dias} dias ({dt_br})")

    vagas_js.append({
        "id": v.get("id", f"v_{idx}"),
        "plat": plat,
        "reg": reg,
        "regLabel": cat_geo,
        "dias": dias,
        "recencia": rec_str,
        "score": v.get("score_afinidade", 90),
        "titulo": v.get("titulo", "Engenheiro Civil"),
        "empresa": v.get("empresa", "Construtora"),
        "local": v.get("local", cat_geo),
        "pdf": v.get("curriculo_recomendado", "Curriculo_Denilson_Barbosa_Orcamentos_Planejamento_Fortaleza_CE.pdf"),
        "email": v.get("email_direto", ""),
        "url": v.get("url", ""),
        "resumo": (v.get("descricao") or "")[:260],
        "motivo": f"Publicada há {dias} dia(s) • Afinidade com {', '.join(v.get('termos_afinidade', ['Engenharia Civil'])[:3])}."
    })

vagas_json_inline = json.dumps(vagas_js, ensure_ascii=False, indent=2)

HTML_CONTENT = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0">
  <meta name="theme-color" content="#0f172a">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <meta name="apple-mobile-web-app-title" content="Radar Vagas">
  <link rel="manifest" href="./manifest.json">
  <link rel="apple-touch-icon" href="./icon-192.png">
  <link rel="icon" type="image/png" href="./icon-192.png">
  <title>Radar de Vagas de Engenharia: Fortaleza, Caruaru & Remoto (≤ 7 Dias)</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    :root {{
      --background: #0f172a;
      --foreground: #f8fafc;
      --card: #1e293b;
      --border: #334155;
      --muted-foreground: #94a3b8;
    }}
  </style>
</head>
<body class="bg-[var(--background)] text-[var(--foreground)] antialiased p-3 md:p-6">
  <div class="max-w-5xl mx-auto space-y-5">
    <!-- Cabeçalho + Botões de Ação Ao Vivo -->
    <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-5 shadow-sm">
      <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <div class="flex flex-wrap items-center gap-2 mb-2">
            <span class="inline-block px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
              ⚡ Vagas Recentes: Máximo 7 Dias
            </span>
            <span class="inline-block px-3 py-1 rounded-full text-xs font-semibold bg-cyan-500/15 text-cyan-300 border border-cyan-500/30">
              ⏰ Varredura: A cada 1 Hora (07h às 20h)
            </span>
            <span class="inline-block px-3 py-1 rounded-full text-xs font-semibold bg-amber-500/15 text-amber-300 border border-amber-500/30">
              👁️ Vagas Clicadas Ocultas
            </span>
            <span id="api-badge" class="inline-block px-2.5 py-1 rounded-full text-xs font-semibold bg-blue-500/15 text-blue-300 border border-blue-500/30">
              Sincronizado
            </span>
            <button onclick="carregarDadosServidor()" title="Sincronizar descartes entre PC e Celular" class="px-2 py-0.5 rounded text-xs bg-slate-800 border border-slate-700 text-slate-300 hover:text-white cursor-pointer">
              🔄 Sincronizar
            </button>
            <button id="btn-gmail-cfg" onclick="abrirModalGmail()" title="Configurar anexo automático de PDF no Gmail" class="px-2.5 py-0.5 rounded text-xs bg-slate-800 border border-slate-700 text-slate-300 hover:text-white cursor-pointer">
              ✉️ Gmail Anexo
            </button>
          </div>
          <h1 class="text-xl md:text-2xl font-bold text-[var(--foreground)]">Radar de Vagas de Engenharia Civil</h1>
          <p class="text-xs md:text-sm text-[var(--muted-foreground)] mt-1">
            Polos: <strong>Fortaleza + 60 km (CE)</strong> • <strong>Caruaru + 60 km (PE)</strong> • <strong>Remoto Brasil</strong>
          </p>
        </div>

        <!-- Botões de Ação -->
        <div class="flex flex-col items-stretch md:items-end gap-2">
          <div class="flex flex-col sm:flex-row flex-wrap gap-2">
            <button id="btn-analisador" onclick="toggleAnalisadorBox()" class="px-4 py-3 rounded-xl font-bold text-xs md:text-sm bg-gradient-to-r from-violet-600 to-indigo-600 hover:from-violet-500 hover:to-indigo-500 text-white shadow-lg transition-all flex items-center justify-center gap-2 cursor-pointer">
              <span>🎯</span>
              <span>Analisar Vaga + Gerar PDF</span>
            </button>
            <button id="btn-bookmarklet" onclick="toggleBookmarkletBox()" class="px-4 py-3 rounded-xl font-bold text-xs md:text-sm bg-gradient-to-r from-amber-500 to-amber-600 hover:from-amber-400 hover:to-amber-500 text-slate-950 shadow-lg transition-all flex items-center justify-center gap-2 cursor-pointer">
              <span>⚡</span>
              <span>Preencher Vagas (1 Toque)</span>
            </button>
            <button id="btn-install-pwa" onclick="instalarAppCelular()" class="px-4 py-3 rounded-xl font-bold text-xs md:text-sm bg-sky-600 hover:bg-sky-500 text-white shadow-lg transition-all flex items-center justify-center gap-2 cursor-pointer">
              <span>📲</span>
              <span id="txt-install-pwa">Adicionar à Tela Inicial</span>
            </button>
            <button id="btn-live-scan" onclick="dispararScanPainel()" class="px-5 py-3 rounded-xl font-bold text-xs md:text-sm bg-emerald-600 hover:bg-emerald-500 text-white shadow-lg transition-all flex items-center justify-center gap-2 cursor-pointer">
              <span id="icon-live-scan">🔄</span>
              <span id="txt-live-scan">Varredura Ao Vivo (≤ 7 Dias)</span>
            </button>
          </div>
          <span id="sub-live-scan" class="text-[11px] text-[var(--muted-foreground)] text-center md:text-right">
            Busca a cada 1 hora (07h às 20h) na nuvem e no servidor local
          </span>
        </div>
      </div>

      <!-- Caixa Guia Visual de Instalação no Celular -->
      <div id="pwa-help-box" class="hidden mt-4 pt-3 border-t border-sky-500/40 bg-sky-950/40 rounded-xl p-4 text-xs space-y-2">
        <div class="flex items-center justify-between">
          <strong class="text-sky-300 text-sm">📲 Como fixar o aplicativo na tela inicial do celular:</strong>
          <button onclick="document.getElementById('pwa-help-box').classList.add('hidden')" class="px-2 py-0.5 rounded bg-slate-800 text-slate-300 cursor-pointer">Fechar ✕</button>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
          <div class="bg-slate-900/90 border border-slate-700 rounded-lg p-3">
            <div class="font-bold text-emerald-400 mb-1">🤖 No Android (Chrome / Samsung Internet):</div>
            <p class="text-slate-200">1. Toque nos <strong>3 pontinhos (⋮)</strong> no canto superior direito.</p>
            <p class="text-slate-200 mt-1">2. Toque em <strong>"Adicionar à tela inicial"</strong> (ou "Instalar aplicativo") e confirme.</p>
          </div>
          <div class="bg-slate-900/90 border border-slate-700 rounded-lg p-3">
            <div class="font-bold text-sky-400 mb-1">🍎 No iPhone / iOS (Safari):</div>
            <p class="text-slate-200">1. Toque no ícone de <strong>Compartilhar (quadrado com seta ⬆️)</strong>.</p>
            <p class="text-slate-200 mt-1">2. Role para baixo e selecione <strong>"Adicionar à Tela de Início"</strong>.</p>
          </div>
        </div>
      </div>

      <!-- Caixa Guia Visual do Bookmarklet (Preenchimento 1-Toque) -->
      <div id="bookmarklet-box" class="hidden mt-4 pt-3 border-t border-amber-500/40 bg-amber-950/40 rounded-xl p-4 text-xs space-y-3">
        <div class="flex items-center justify-between">
          <strong class="text-amber-300 text-sm">⚡ Preenchimento Automático em Formulários de Construtoras:</strong>
          <button onclick="document.getElementById('bookmarklet-box').classList.add('hidden')" class="px-2 py-0.5 rounded bg-slate-800 text-slate-300 cursor-pointer">Fechar ✕</button>
        </div>
        <p class="text-slate-200">
          O <strong>Bookmarklet</strong> é um favorito inteligente que você salva no navegador. Ao abrir a página de <strong>"Trabalhe Conosco"</strong> de qualquer construtora (BSPAR, Colmeia, C. Rolim, Moura Dubeux, etc.), basta tocar nesse favorito: ele preenche Nome, E-mail, Telefone/WhatsApp, LinkedIn, Cargo e Mensagem de Apresentação sozinho, destacando os campos preenchidos em verde!
        </p>

        <div class="bg-slate-900/90 border border-amber-500/30 rounded-lg p-3 flex flex-col sm:flex-row items-center justify-between gap-3">
          <div>
            <div class="text-slate-300 font-semibold mb-1">🖥️ No Computador (Chrome / Edge):</div>
            <p class="text-[11px] text-slate-400">Arraste o botão amarelo abaixo direto para a sua barra de favoritos do navegador:</p>
            <div class="mt-2">
              <a id="bookmarklet-link" href="#" class="px-4 py-2 rounded-lg bg-amber-400 hover:bg-amber-300 text-slate-950 font-extrabold text-xs inline-flex items-center gap-1.5 shadow-md cursor-grab active:cursor-grabbing">
                <span>⚡ Preencher Vaga (Denilson)</span>
              </a>
            </div>
          </div>
          <div class="border-t sm:border-t-0 sm:border-l border-slate-700 pt-2 sm:pt-0 sm:pl-4 w-full sm:w-auto text-center sm:text-left">
            <div class="text-slate-300 font-semibold mb-1">📱 No Celular (Android / iPhone):</div>
            <button onclick="copiarCodigoBookmarklet()" id="btn-copiar-bm" class="w-full px-4 py-2.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs shadow-md transition-all cursor-pointer flex items-center justify-center gap-2">
              <span>📋</span> Copiar Código do Favorito
            </button>
            <span id="bm-copy-status" class="block text-[11px] text-emerald-400 font-semibold mt-1 hidden text-center">Código copiado! Cole no URL do favorito.</span>
          </div>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
          <div class="bg-slate-900/90 border border-slate-700 rounded-lg p-3">
            <div class="font-bold text-emerald-400 mb-1">🤖 Como instalar no Chrome do Celular (Android):</div>
            <p class="text-slate-300">1. Toque no botão verde acima <strong>"Copiar Código do Favorito"</strong>.</p>
            <p class="text-slate-300 mt-1">2. Salve esta página nos favoritos tocando nos <strong>3 pontinhos (⋮) ➔ Estrela (⭐)</strong>.</p>
            <p class="text-slate-300 mt-1">3. Toque em <strong>Editar</strong> (na barra inferior que aparece) ou vá em <strong>Favoritos</strong>.</p>
            <p class="text-slate-300 mt-1">4. Troque o nome para <strong>⚡ Preencher Vaga</strong> e no campo <strong>URL</strong> apague tudo e cole o código copiado.</p>
            <p class="text-emerald-300 font-semibold mt-2 pt-1 border-t border-slate-700">👉 Como usar: Ao abrir qualquer construtora, toque na barra de endereços, digite <em>Preencher</em> e selecione o favorito que aparecer!</p>
          </div>
          <div class="bg-slate-900/90 border border-slate-700 rounded-lg p-3">
            <div class="font-bold text-sky-400 mb-1">🍎 Como instalar no iPhone (Safari / Chrome):</div>
            <p class="text-slate-300">1. Toque no botão verde acima <strong>"Copiar Código do Favorito"</strong>.</p>
            <p class="text-slate-300 mt-1">2. Favorite esta página tocando no botão <strong>Compartilhar (quadrado com seta) ➔ Adicionar aos Favoritos</strong>.</p>
            <p class="text-slate-300 mt-1">3. Abra o painel de <strong>Favoritos</strong>, toque em <strong>Editar</strong> e selecione o favorito salvo.</p>
            <p class="text-slate-300 mt-1">4. Altere o nome para <strong>⚡ Preencher Vaga</strong> e no campo de endereço cole o código copiado.</p>
            <p class="text-sky-300 font-semibold mt-2 pt-1 border-t border-slate-700">👉 Como usar: No site da construtora, abra seus favoritos e toque em <em>⚡ Preencher Vaga</em>.</p>
          </div>
        </div>
      </div>

      <!-- Caixa Analisador de Vaga por Link + Gerador de Currículo PDF + Guia Gupy/ATS -->
      <div id="analisador-box" class="hidden mt-4 pt-3 border-t border-violet-500/40 bg-violet-950/30 rounded-xl p-4 text-xs space-y-3">
        <div class="flex items-center justify-between">
          <strong class="text-violet-300 text-sm">🎯 Analisador de Vaga por Link + Currículo PDF Sob Medida & Otimizador Gupy</strong>
          <button onclick="document.getElementById('analisador-box').classList.add('hidden')" class="px-2 py-0.5 rounded bg-slate-800 text-slate-300 cursor-pointer">Fechar ✕</button>
        </div>
        <p class="text-slate-300">
          Cole o link de qualquer vaga (Gupy, LinkedIn, Indeed ou portal de construtora). O sistema lê os requisitos, calcula sua compatibilidade, gera um <strong>currículo PDF exclusivo</strong> para essa vaga e entrega os textos prontos para melhorar seu ranqueamento na Gupy e no LinkedIn.
        </p>
        <div class="flex flex-col sm:flex-row gap-2">
          <input id="inp-vaga-url" type="url" placeholder="Cole aqui o link da vaga (ex: https://empresa.gupy.io/job/...)" class="flex-1 bg-[var(--background)] border border-[var(--border)] rounded-lg px-3 py-2.5 text-xs text-white" />
          <button id="btn-rodar-analise" onclick="analisarLinkVaga()" class="px-4 py-2.5 rounded-lg font-bold text-xs bg-violet-600 hover:bg-violet-500 text-white shadow cursor-pointer flex items-center justify-center gap-1.5">
            <span>🔍</span> Analisar e Gerar PDF
          </button>
        </div>
        <div>
          <button type="button" onclick="document.getElementById('analisador-manual-wrap').classList.toggle('hidden')" class="text-[11px] text-violet-300 underline cursor-pointer">
            + O site exige login? Clique para colar a descrição da vaga manualmente
          </button>
          <div id="analisador-manual-wrap" class="hidden mt-2 space-y-2">
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
              <input id="inp-vaga-titulo-manual" type="text" placeholder="Cargo da vaga (opcional)" class="bg-[var(--background)] border border-[var(--border)] rounded-lg px-3 py-2 text-xs text-white" />
              <input id="inp-vaga-empresa-manual" type="text" placeholder="Nome da empresa (opcional)" class="bg-[var(--background)] border border-[var(--border)] rounded-lg px-3 py-2 text-xs text-white" />
            </div>
            <textarea id="inp-vaga-texto-manual" rows="4" placeholder="Cole aqui a descrição e os requisitos da vaga..." class="w-full bg-[var(--background)] border border-[var(--border)] rounded-lg p-2.5 text-xs text-white"></textarea>
          </div>
        </div>
        <div id="analisador-erro" class="hidden rounded-lg p-2.5 bg-amber-500/20 border border-amber-500/40 text-amber-200 font-semibold"></div>
        <div id="analisador-resultado" class="hidden space-y-3 pt-2 border-t border-violet-500/30">
          <div class="flex flex-col md:flex-row md:items-center justify-between gap-3 bg-slate-900/90 border border-slate-700 rounded-xl p-3.5">
            <div>
              <div class="flex flex-wrap items-center gap-2">
                <span id="res-vaga-score" class="px-2.5 py-0.5 rounded-full text-xs font-extrabold bg-emerald-500/20 text-emerald-300 border border-emerald-500/40">95% Compatível</span>
                <span id="res-vaga-local" class="text-[11px] text-slate-400"></span>
              </div>
              <h4 id="res-vaga-titulo" class="font-bold text-sm text-white mt-1"></h4>
              <p id="res-vaga-empresa" class="text-xs text-violet-300 font-semibold"></p>
            </div>
            <a id="btn-baixar-pdf-vaga" href="#" target="_blank" download class="px-4 py-2.5 rounded-xl text-xs font-bold bg-emerald-600 hover:bg-emerald-500 text-white shadow-lg flex items-center justify-center gap-2 whitespace-nowrap">
              <span>📄</span> Baixar Currículo PDF Otimizado
            </a>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div class="bg-slate-900/80 border border-slate-700 rounded-lg p-3 space-y-1.5">
              <div class="font-bold text-emerald-400">✅ Pontos Fortes do seu Perfil para esta Vaga</div>
              <ul id="res-pontos-fortes" class="list-disc pl-4 space-y-1 text-slate-200"></ul>
            </div>
            <div class="bg-slate-900/80 border border-slate-700 rounded-lg p-3 space-y-2">
              <div class="flex items-center justify-between">
                <span class="font-bold text-cyan-300">🏷️ Palavras-chave para Habilidades (Gupy / LinkedIn)</span>
                <button type="button" onclick="copiarTextoDireto('tags')" class="px-2 py-0.5 rounded bg-slate-800 hover:bg-slate-700 text-[11px] text-white border border-slate-600 cursor-pointer">📋 Copiar Tags</button>
              </div>
              <div id="res-tags-ats" class="flex flex-wrap gap-1.5"></div>
            </div>
          </div>

          <div class="bg-slate-900/80 border border-slate-700 rounded-lg p-3 space-y-2">
            <div class="flex items-center justify-between">
              <span class="font-bold text-amber-300">📝 Resumo Profissional Pronto para Colar na Gupy / LinkedIn</span>
              <button type="button" onclick="copiarTextoDireto('resumo')" class="px-2.5 py-1 rounded bg-emerald-600 hover:bg-emerald-500 text-[11px] font-bold text-white cursor-pointer">📋 Copiar Resumo</button>
            </div>
            <textarea id="res-resumo-gupy" rows="4" readonly class="w-full bg-[var(--background)] border border-[var(--border)] rounded-lg p-2.5 text-xs text-slate-200"></textarea>
          </div>

          <div class="bg-slate-900/80 border border-slate-700 rounded-lg p-3 space-y-1.5">
            <div class="font-bold text-violet-300">🚀 Como Subir no Ranking dos Recrutadores (Gupy / Plataformas)</div>
            <ul id="res-dicas-plataforma" class="list-disc pl-4 space-y-1 text-slate-300"></ul>
          </div>
        </div>
      </div>

      <!-- Barra de Progresso da Varredura -->
      <div id="scan-progress-wrap" class="hidden mt-4 pt-3 border-t border-[var(--border)]">
        <div class="flex justify-between text-xs font-semibold text-emerald-400 mb-1">
          <span id="scan-progress-msg">Iniciando varredura (≤ 7 dias)...</span>
          <span id="scan-progress-pct">15%</span>
        </div>
        <div class="w-full h-2 bg-[var(--background)] rounded-full overflow-hidden">
          <div id="scan-progress-bar" class="h-full bg-gradient-to-r from-emerald-500 to-cyan-400 transition-all duration-300" style="width: 15%"></div>
        </div>
      </div>

      <!-- Placar Rápido com 5 Plataformas -->
      <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-2 text-center mt-4 pt-4 border-t border-[var(--border)]">
        <div class="bg-[var(--background)] border border-[var(--border)] rounded-lg p-2.5">
          <div class="text-xs font-bold text-emerald-400">Construtoras (RH)</div>
          <div class="text-xs text-[var(--muted-foreground)] mt-0.5" id="count-const">0 Murais</div>
        </div>
        <div class="bg-[var(--background)] border border-[var(--border)] rounded-lg p-2.5">
          <div class="text-xs font-bold text-indigo-400">Indeed Brasil</div>
          <div class="text-xs text-[var(--muted-foreground)] mt-0.5" id="count-indeed">0 Vagas</div>
        </div>
        <div class="bg-[var(--background)] border border-[var(--border)] rounded-lg p-2.5">
          <div class="text-xs font-bold text-blue-400">LinkedIn Vagas</div>
          <div class="text-xs text-[var(--muted-foreground)] mt-0.5" id="count-linkedin">0 Vagas</div>
        </div>
        <div class="bg-[var(--background)] border border-[var(--border)] rounded-lg p-2.5">
          <div class="text-xs font-bold text-cyan-400">Gupy</div>
          <div class="text-xs text-[var(--muted-foreground)] mt-0.5" id="count-gupy">0 Vagas</div>
        </div>
        <div class="bg-[var(--background)] border border-[var(--border)] rounded-lg p-2.5">
          <div class="text-xs font-bold text-purple-400">Posts Feed</div>
          <div class="text-xs text-[var(--muted-foreground)] mt-0.5" id="count-posts">0 Posts</div>
        </div>
      </div>
    </div>

    <!-- Os 4 Currículos Salvos (Download Direto no Celular e PC) -->
    <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 shadow-sm">
      <h3 class="text-xs font-bold uppercase tracking-wider text-[var(--muted-foreground)] mb-3">
        📄 4 Currículos PDF Estratégicos (Toque para baixar ou enviar):
      </h3>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
        <div class="bg-[var(--background)] border border-[var(--border)] rounded-lg p-3 space-y-1.5">
          <div class="font-bold text-emerald-400">📍 Fortaleza + 60km e Remoto (Cabeçalho: Eusébio, CE)</div>
          <a id="dl-for-orc" href="./pdf/Curriculo_Denilson_Barbosa_Orcamentos_Planejamento_Fortaleza_CE.pdf" target="_blank" class="block font-mono truncate text-blue-400 hover:underline">⬇ Curriculo_Denilson_Barbosa_Orcamentos_Planejamento_Fortaleza_CE.pdf</a>
          <a id="dl-for-obr" href="./pdf/Curriculo_Denilson_Barbosa_Gestao_Obras_Projetos_Fortaleza_CE.pdf" target="_blank" class="block font-mono truncate text-blue-400 hover:underline">⬇ Curriculo_Denilson_Barbosa_Gestao_Obras_Projetos_Fortaleza_CE.pdf</a>
        </div>
        <div class="bg-[var(--background)] border border-[var(--border)] rounded-lg p-3 space-y-1.5">
          <div class="font-bold text-amber-400">📍 Caruaru + 60km (Cabeçalho: Caruaru, PE)</div>
          <a id="dl-car-orc" href="./pdf/Curriculo_Denilson_Barbosa_Orcamentos_Planejamento_Caruaru_PE.pdf" target="_blank" class="block font-mono truncate text-blue-400 hover:underline">⬇ Curriculo_Denilson_Barbosa_Orcamentos_Planejamento_Caruaru_PE.pdf</a>
          <a id="dl-car-obr" href="./pdf/Curriculo_Denilson_Barbosa_Gestao_Obras_Projetos_Caruaru_PE.pdf" target="_blank" class="block font-mono truncate text-blue-400 hover:underline">⬇ Curriculo_Denilson_Barbosa_Gestao_Obras_Projetos_Caruaru_PE.pdf</a>
        </div>
      </div>
    </div>

    <!-- Filtros Duplos + Vagas Ocultas -->
    <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-5 shadow-sm">
      <div class="flex flex-col gap-3 mb-4">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <span class="text-xs font-bold uppercase tracking-wider text-[var(--muted-foreground)]">1. Filtrar por Plataforma:</span>
          <div class="flex flex-wrap gap-1.5">
            <button onclick="setPlat('todas')" id="plat-todas" class="px-3 py-1 rounded-lg text-xs font-semibold bg-blue-600 text-white cursor-pointer">Todas</button>
            <button onclick="setPlat('Banco de Talentos (Construtora)')" id="plat-Banco de Talentos (Construtora)" class="px-3 py-1 rounded-lg text-xs font-semibold bg-[var(--background)] border border-[var(--border)] cursor-pointer">Construtoras (Trabalhe Conosco)</button>
            <button onclick="setPlat('Indeed')" id="plat-Indeed" class="px-3 py-1 rounded-lg text-xs font-semibold bg-[var(--background)] border border-[var(--border)] cursor-pointer">Indeed Brasil</button>
            <button onclick="setPlat('LinkedIn Vagas')" id="plat-LinkedIn Vagas" class="px-3 py-1 rounded-lg text-xs font-semibold bg-[var(--background)] border border-[var(--border)] cursor-pointer">LinkedIn Vagas</button>
            <button onclick="setPlat('Gupy')" id="plat-Gupy" class="px-3 py-1 rounded-lg text-xs font-semibold bg-[var(--background)] border border-[var(--border)] cursor-pointer">Gupy</button>
            <button onclick="setPlat('Publicação LinkedIn')" id="plat-Publicação LinkedIn" class="px-3 py-1 rounded-lg text-xs font-semibold bg-[var(--background)] border border-[var(--border)] cursor-pointer">Posts Feed</button>
          </div>
        </div>

        <div class="flex flex-wrap items-center justify-between gap-2 border-t border-[var(--border)] pt-3">
          <span class="text-xs font-bold uppercase tracking-wider text-[var(--muted-foreground)]">2. Filtrar por Região:</span>
          <div class="flex flex-wrap gap-1.5">
            <button onclick="setReg('todas')" id="reg-todas" class="px-3 py-1 rounded-lg text-xs font-semibold bg-emerald-600 text-white cursor-pointer">Todas as Regiões</button>
            <button onclick="setReg('fortaleza')" id="reg-fortaleza" class="px-3 py-1 rounded-lg text-xs font-semibold bg-[var(--background)] border border-[var(--border)] cursor-pointer">Fortaleza + 60km (CE)</button>
            <button onclick="setReg('caruaru')" id="reg-caruaru" class="px-3 py-1 rounded-lg text-xs font-semibold bg-[var(--background)] border border-[var(--border)] cursor-pointer">Caruaru + 60km (PE)</button>
            <button onclick="setReg('remoto')" id="reg-remoto" class="px-3 py-1 rounded-lg text-xs font-semibold bg-[var(--background)] border border-[var(--border)] cursor-pointer">Remoto Brasil</button>
          </div>
        </div>

        <div class="flex flex-wrap items-center justify-between gap-2 border-t border-[var(--border)] pt-3 text-xs text-[var(--muted-foreground)]">
          <span>💡 Toque em <strong>"✉️ Candidatura Rápida (1 Toque)"</strong> para abrir seu e-mail já preenchido com seu currículo em anexo e texto profissional.</span>
          <div class="flex items-center gap-2">
            <span id="clicadas-info" class="font-semibold text-amber-400">0 vagas já clicadas ocultadas</span>
            <button onclick="restaurarVagasClicadas()" class="px-2 py-0.5 rounded bg-[var(--background)] border border-[var(--border)] hover:text-white cursor-pointer">Restaurar</button>
          </div>
        </div>
      </div>

      <div id="jobs-container" class="space-y-3"></div>
    </div>

    <!-- Área de Carta de Apresentação -->
    <div id="carta-box" class="hidden bg-[var(--card)] border-2 border-blue-500/40 rounded-xl p-5 shadow-md">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-2">
        <h3 class="font-bold text-base" id="carta-titulo">Carta de Apresentação / Mensagem ao Recrutador</h3>
        <button onclick="copiarCarta()" class="px-3.5 py-1.5 rounded-lg text-xs font-bold bg-emerald-600 text-white hover:bg-emerald-500 cursor-pointer flex items-center justify-center gap-1.5 shadow">
          <span>📋</span> Copiar Carta Completa
        </button>
      </div>
      <p class="text-xs text-[var(--muted-foreground)] mb-2" id="carta-pdf-indicado"></p>

      <!-- Botões de Cópia Rápida 1-Toque -->
      <div class="flex flex-wrap items-center gap-1.5 mb-3 p-2.5 bg-slate-900/80 rounded-lg border border-[var(--border)]">
        <span class="text-xs font-bold text-amber-300 mr-1 flex items-center gap-1">⚡ Copiar Dado:</span>
        <button onclick="copiarDadoIndividual('nome')" class="px-2.5 py-1 rounded-md text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 cursor-pointer">👤 Nome</button>
        <button onclick="copiarDadoIndividual('email')" class="px-2.5 py-1 rounded-md text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 cursor-pointer">✉️ E-mail</button>
        <button onclick="copiarDadoIndividual('tel')" class="px-2.5 py-1 rounded-md text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 cursor-pointer">📱 WhatsApp</button>
        <button onclick="copiarDadoIndividual('linkedin')" class="px-2.5 py-1 rounded-md text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 cursor-pointer">💼 LinkedIn</button>
        <button onclick="copiarDadoIndividual('pdf')" class="px-2.5 py-1 rounded-md text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 cursor-pointer">📄 Link do PDF</button>
        <button onclick="copiarDadoIndividual('cargo')" class="px-2.5 py-1 rounded-md text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 cursor-pointer">🎯 Cargo</button>
        <span id="toast-copia-rapida" class="text-xs text-emerald-400 font-semibold ml-auto hidden">Copiado!</span>
      </div>

      <textarea id="carta-texto" rows="11" class="w-full bg-[var(--background)] text-[var(--foreground)] border border-[var(--border)] rounded-lg p-3 text-xs font-mono"></textarea>
    </div>
  </div>

  <!-- Modal Configuração Gmail (Rascunho com PDF em Anexo) -->
  <div id="modal-gmail-cfg" class="hidden fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="bg-[var(--card)] border border-cyan-500/40 rounded-2xl max-w-md w-full p-5 shadow-2xl space-y-4">
      <div class="flex items-center justify-between">
        <h3 class="font-bold text-base text-cyan-300">✉️ Anexo Automático de PDF no Gmail</h3>
        <button onclick="fecharModalGmail()" class="px-2 py-0.5 rounded bg-slate-800 text-slate-300 text-xs cursor-pointer">Fechar ✕</button>
      </div>
      <p class="text-xs text-slate-300 leading-relaxed">
        Para criar rascunhos diretamente no seu Gmail já com o currículo em PDF anexado, informe seu e-mail e uma <strong>Senha de App do Google</strong> (16 dígitos).
      </p>
      <div class="bg-slate-900/90 border border-slate-700 rounded-lg p-3 text-[11px] text-slate-300 space-y-1">
        <div>1. Acesse <a href="https://myaccount.google.com/apppasswords" target="_blank" class="text-cyan-400 underline font-semibold">myaccount.google.com/apppasswords ↗</a></div>
        <div>2. Digite um nome (ex: <em>Radar Vagas</em>) e clique em <strong>Criar</strong>.</div>
        <div>3. Copie a senha de 16 caracteres gerada e cole abaixo.</div>
      </div>
      <div class="space-y-2.5">
        <div>
          <label class="block text-xs font-semibold text-slate-300 mb-1">Seu Gmail</label>
          <input id="inp-gmail-email" type="email" value="denilsonb20@gmail.com" class="w-full bg-[var(--background)] border border-[var(--border)] rounded-lg px-3 py-2 text-xs text-white" />
        </div>
        <div>
          <label class="block text-xs font-semibold text-slate-300 mb-1">Senha de App (16 dígitos)</label>
          <input id="inp-gmail-pass" type="password" placeholder="xxxx xxxx xxxx xxxx" class="w-full bg-[var(--background)] border border-[var(--border)] rounded-lg px-3 py-2 text-xs text-white font-mono" />
        </div>
      </div>
      <div id="gmail-cfg-msg" class="hidden text-xs font-semibold rounded-lg p-2.5"></div>
      <div class="flex justify-end gap-2 pt-1">
        <button onclick="fecharModalGmail()" class="px-3.5 py-2 rounded-lg text-xs font-semibold bg-slate-800 text-slate-300 hover:text-white cursor-pointer">Cancelar</button>
        <button id="btn-salvar-gmail" onclick="salvarConfigGmail()" class="px-4 py-2 rounded-lg text-xs font-bold bg-cyan-600 hover:bg-cyan-500 text-white cursor-pointer">Salvar e Testar</button>
      </div>
    </div>
  </div>

  <script>
    const IS_GITHUB_PAGES = window.location.hostname.includes("github.io");
    const API_BASE = window.location.origin.includes("3456") ? window.location.origin : "http://" + window.location.hostname + ":3456";
    const GITHUB_PAGES_BASE = "https://denilsonb20-prog.github.io/radar-vagas-engenharia";
    const BOOKMARKLET_CODE = {bookmarklet_json_inline};

    let ultimoPdfUrl = "";
    const DADOS_CANDIDATO = {{
      nome: "Marcos Denílson Barbosa dos Santos",
      email: "denilsonb20@gmail.com",
      tel: "(88) 99627-1246",
      cargo: "Engenheiro Civil - Orçamentos e Planejamento",
      linkedin: "https://linkedin.com/in/denilsonbarbosasantos",
      pdfUrl: "https://denilsonb20-prog.github.io/radar-vagas-engenharia/pdf/Curriculo_Denilson_Barbosa_Orcamentos_Planejamento_Fortaleza_CE.pdf"
    }};

    function toggleBookmarkletBox() {{
      const box = document.getElementById("bookmarklet-box");
      if (box) {{
        box.classList.toggle("hidden");
        if (!box.classList.contains("hidden")) {{
          box.scrollIntoView({{ behavior: "smooth" }});
        }}
      }}
    }}

    function copiarCodigoBookmarklet() {{
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(BOOKMARKLET_CODE);
      }} else {{
        const ta = document.createElement("textarea");
        ta.value = BOOKMARKLET_CODE;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
      }}
      const st = document.getElementById("bm-copy-status");
      if (st) {{
        st.classList.remove("hidden");
        setTimeout(() => st.classList.add("hidden"), 3500);
      }}
    }}

    function copiarDadoIndividual(tipo) {{
      let val = "";
      if (tipo === "nome") val = DADOS_CANDIDATO.nome;
      else if (tipo === "email") val = DADOS_CANDIDATO.email;
      else if (tipo === "tel") val = DADOS_CANDIDATO.tel;
      else if (tipo === "linkedin") val = DADOS_CANDIDATO.linkedin;
      else if (tipo === "cargo") val = DADOS_CANDIDATO.cargo;
      else if (tipo === "pdf") val = ultimoPdfUrl || DADOS_CANDIDATO.pdfUrl;

      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(val);
      }} else {{
        const ta = document.createElement("textarea");
        ta.value = val;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
      }}

      const toast = document.getElementById("toast-copia-rapida");
      if (toast) {{
        toast.textContent = `Copiado: ${{val.slice(0, 18)}}...`;
        toast.classList.remove("hidden");
        setTimeout(() => toast.classList.add("hidden"), 2500);
      }}
    }}

    const STORAGE_KEY_CLICADAS = "radar_vagas_clicadas_ids";
    let clicadasSet = new Set();
    try {{
      const saved = JSON.parse(localStorage.getItem(STORAGE_KEY_CLICADAS) || "[]");
      saved.forEach(x => clicadasSet.add(String(x)));
    }} catch (e) {{}}

    let filtroPlat = "todas";
    let filtroReg = "todas";

    let VAGAS = {vagas_json_inline};

    function foiClicada(v) {{
      return clicadasSet.has(String(v.id)) || (v.url && clicadasSet.has(String(v.url).trim()));
    }}

    function salvarClicadasLocal() {{
      try {{
        localStorage.setItem(STORAGE_KEY_CLICADAS, JSON.stringify(Array.from(clicadasSet)));
      }} catch (e) {{}}
    }}

    function registrarCliqueVaga(id, url) {{
      if (id) clicadasSet.add(String(id));
      if (url) clicadasSet.add(String(url).trim());
      salvarClicadasLocal();

      if (!IS_GITHUB_PAGES) {{
        fetch(`${{API_BASE}}/api/marcar_clicada`, {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{ id: String(id), url: String(url || "").trim() }})
        }}).catch(() => {{}});
      }}

      setTimeout(() => {{
        atualizarPlacar();
        renderVagas();
      }}, 250);
    }}

    function restaurarVagasClicadas() {{
      clicadasSet.clear();
      salvarClicadasLocal();
      if (!IS_GITHUB_PAGES) {{
        fetch(`${{API_BASE}}/api/limpar_clicadas`, {{ method: "POST" }}).catch(() => {{}});
      }}
      atualizarPlacar();
      renderVagas();
    }}

    function atualizarPlacar() {{
      const visiveis = VAGAS.filter(v => !foiClicada(v) && (v.dias === undefined || v.dias <= 7));
      const cConst = visiveis.filter(v => v.plat === "Banco de Talentos (Construtora)").length;
      const cInd = visiveis.filter(v => v.plat === "Indeed").length;
      const cLin = visiveis.filter(v => v.plat === "LinkedIn Vagas").length;
      const cGupy = visiveis.filter(v => v.plat === "Gupy").length;
      const cPos = visiveis.filter(v => v.plat === "Publicação LinkedIn").length;

      document.getElementById("count-const").textContent = `${{cConst}} Portais`;
      document.getElementById("count-indeed").textContent = `${{cInd}} Vagas`;
      document.getElementById("count-linkedin").textContent = `${{cLin}} Vagas`;
      document.getElementById("count-gupy").textContent = `${{cGupy}} Vagas`;
      document.getElementById("count-posts").textContent = `${{cPos}} Posts`;

      const ocultadas = VAGAS.filter(v => foiClicada(v)).length;
      const elInfo = document.getElementById("clicadas-info");
      if (elInfo) {{
        elInfo.textContent = `${{ocultadas}} vaga(s) já clicada(s) ocultada(s)`;
      }}
    }}

    function setPlat(p) {{
      filtroPlat = p;
      ["todas", "Banco de Talentos (Construtora)", "Indeed", "LinkedIn Vagas", "Gupy", "Publicação LinkedIn"].forEach(k => {{
        const b = document.getElementById("plat-" + k);
        if (b) {{
          b.className = (k === p)
            ? "px-3 py-1 rounded-lg text-xs font-semibold bg-blue-600 text-white cursor-pointer"
            : "px-3 py-1 rounded-lg text-xs font-semibold bg-[var(--background)] border border-[var(--border)] cursor-pointer";
        }}
      }});
      renderVagas();
    }}

    function setReg(r) {{
      filtroReg = r;
      ["todas", "fortaleza", "caruaru", "remoto"].forEach(k => {{
        const b = document.getElementById("reg-" + k);
        if (b) {{
          b.className = (k === r)
            ? "px-3 py-1 rounded-lg text-xs font-semibold bg-emerald-600 text-white cursor-pointer"
            : "px-3 py-1 rounded-lg text-xs font-semibold bg-[var(--background)] border border-[var(--border)] cursor-pointer";
        }}
      }});
      renderVagas();
    }}

    function obterDadosEmail(v) {{
      const tituloVaga = v.titulo.replace(/\\[.*?\\]/g, "").trim();
      const assunto = `Candidatura: ${{tituloVaga}} - Denilson Barbosa (Engenheiro Civil)`;
      
      let locMsg = "";
      if (v.reg === "fortaleza") {{
        locMsg = "Resido atualmente em Eusébio/CE, com total disponibilidade para atuação presencial imediata em Fortaleza, Região Metropolitana e Pecém.";
      }} else if (v.reg === "caruaru") {{
        const cid = (v.local || "Caruaru").split("(")[0].trim();
        locMsg = `Estou em processo de mudança planejada para Caruaru/PE, com disponibilidade para atuação presencial imediata em ${{cid}} e em todo o Agreste e eixo da BR-232.`;
      }} else {{
        locMsg = "Conto com estrutura completa para atuação 100% remota imediata e disponibilidade para viagens técnicas sempre que necessário.";
      }}

      const corpo =
        `Prezada equipe de seleção e RH da ${{v.empresa}},\\n\\n` +
        `Apresento meu currículo para avaliação na oportunidade de ${{tituloVaga}}.\\n\\n` +
        `Sou Engenheiro Civil graduado pela UFERSA, com pós-graduação em Construção Civil e MBA em Projetos de Instalações Prediais pelo IPOG. Nos últimos 5 anos, atuei diretamente com engenharia de custos, orçamentos executivos (CPUs, SINAPI/SICRO), planejamento físico-financeiro e gestão de obras públicas e privadas.\\n\\n` +
        `Na SS&B Construtora, estruturei um banco próprio com mais de 250 composições de custos unitários e conduzi a revisão técnica e tributária do orçamento de um contrato de R$ 60 milhões, viabilizando uma redução real de R$ 1,2 milhão no fechamento. Antes disso, exerci o cargo de Diretor de Engenharia na Prefeitura de Mossoró, coordenando equipes multidisciplinares e fiscalização de obras hospitalares e educacionais, onde liderei uma revisão técnica que evitou perdas estimadas em 10% do custo da obra.\\n\\n` +
        `${{locMsg}}\\n\\n` +
        `Segue em anexo o meu currículo completo em PDF, detalhando minha experiência com AutoCAD, Revit (BIM), MS Project, Eberick e bases referenciais de preços. Fico à disposição para uma entrevista.\\n\\n` +
        `Atenciosamente,\\n` +
        `Marcos Denílson Barbosa dos Santos (Denilson Barbosa)\\n` +
        `Engenheiro Civil | CREA Ativo\\n` +
        `Telefone/WhatsApp: (88) 99627-1246\\n` +
        `E-mail: denilsonb20@gmail.com\\n` +
        `LinkedIn: https://linkedin.com/in/denilsonbarbosasantos`;

      return {{ assunto, corpo }};
    }}

    function obterMailtoLink(v) {{
      const dados = obterDadosEmail(v);
      return `mailto:${{v.email}}?subject=${{encodeURIComponent(dados.assunto)}}&body=${{encodeURIComponent(dados.corpo)}}`;
    }}

    let pendingGmailVagaId = null;

    function obterApiEmailBase() {{
      return IS_GITHUB_PAGES ? "http://127.0.0.1:3456" : API_BASE;
    }}

    function abrirModalGmail() {{
      const m = document.getElementById("modal-gmail-cfg");
      const msg = document.getElementById("gmail-cfg-msg");
      if (msg) msg.classList.add("hidden");
      if (m) m.classList.remove("hidden");
    }}

    function fecharModalGmail() {{
      const m = document.getElementById("modal-gmail-cfg");
      if (m) m.classList.add("hidden");
      pendingGmailVagaId = null;
    }}

    async function verificarStatusGmail() {{
      try {{
        const r = await fetch(`${{obterApiEmailBase()}}/api/gmail_status`, {{ mode: "cors" }});
        if (!r.ok) return;
        const d = await r.json();
        const btn = document.getElementById("btn-gmail-cfg");
        if (btn && d.configured) {{
          btn.textContent = "✉️ Gmail Anexo: Ativo";
          btn.className = "px-2.5 py-0.5 rounded text-xs bg-emerald-500/20 border border-emerald-500/40 text-emerald-300 cursor-pointer";
        }}
        const inpEmail = document.getElementById("inp-gmail-email");
        if (inpEmail && d.email) inpEmail.value = d.email;
      }} catch (e) {{}}
    }}

    async function salvarConfigGmail() {{
      const email = (document.getElementById("inp-gmail-email").value || "").trim();
      const appPass = (document.getElementById("inp-gmail-pass").value || "").trim();
      const msg = document.getElementById("gmail-cfg-msg");
      const btn = document.getElementById("btn-salvar-gmail");
      btn.disabled = true;
      btn.textContent = "Testando...";
      msg.classList.add("hidden");
      try {{
        const r = await fetch(`${{obterApiEmailBase()}}/api/gmail_config`, {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{ email, app_password: appPass }})
        }});
        const d = await r.json();
        if (!r.ok || !d.ok) {{
          msg.textContent = d.error || "Não foi possível validar a senha.";
          msg.className = "text-xs font-semibold rounded-lg p-2.5 bg-red-500/20 text-red-300 border border-red-500/30";
          msg.classList.remove("hidden");
          return;
        }}
        msg.textContent = "Gmail conectado com sucesso!";
        msg.className = "text-xs font-semibold rounded-lg p-2.5 bg-emerald-500/20 text-emerald-300 border border-emerald-500/30";
        msg.classList.remove("hidden");
        verificarStatusGmail();
        const vagaPendente = pendingGmailVagaId;
        setTimeout(() => {{
          fecharModalGmail();
          if (vagaPendente) enviarParaRascunhoGmail(vagaPendente, null);
        }}, 700);
      }} catch (e) {{
        msg.textContent = "Servidor local offline. Certifique-se de que o PC está ligado com o servidor rodando.";
        msg.className = "text-xs font-semibold rounded-lg p-2.5 bg-amber-500/20 text-amber-300 border border-amber-500/30";
        msg.classList.remove("hidden");
      }} finally {{
        btn.disabled = false;
        btn.textContent = "Salvar e Testar";
      }}
    }}

    async function enviarParaRascunhoGmail(vagaId, btnEl) {{
      const v = VAGAS.find(x => String(x.id) === String(vagaId));
      if (!v || !v.email) return;
      const dados = obterDadosEmail(v);
      const originalHtml = btnEl ? btnEl.innerHTML : "";
      if (btnEl) {{
        btnEl.disabled = true;
        btnEl.innerHTML = "<span>⏳</span> Anexando PDF...";
      }}
      try {{
        const r = await fetch(`${{obterApiEmailBase()}}/api/gmail_draft`, {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{
            to: v.email,
            subject: dados.assunto,
            body: dados.corpo,
            pdf: v.pdf
          }})
        }});
        const d = await r.json();
        if (r.ok && d.ok) {{
          registrarCliqueVaga(v.id, v.url);
          window.open(d.draft_url || "https://mail.google.com/mail/u/0/#drafts", "_blank");
          return;
        }}
        if (d.needs_config) {{
          pendingGmailVagaId = v.id;
          abrirModalGmail();
          return;
        }}
        alert(d.error || "Erro ao criar rascunho no Gmail.");
      }} catch (e) {{
        if (confirm("Servidor local inacessível nesta rede para anexar o PDF automaticamente.\\n\\nDeseja abrir o e-mail padrão (sem anexo) mesmo assim?")) {{
          registrarCliqueVaga(v.id, v.url);
          window.location.href = obterMailtoLink(v);
        }}
      }} finally {{
        if (btnEl) {{
          btnEl.disabled = false;
          btnEl.innerHTML = originalHtml;
        }}
      }}
    }}

    function renderVagas() {{
      const container = document.getElementById("jobs-container");
      container.innerHTML = "";
      const lista = VAGAS.filter(v => {{
        if (foiClicada(v)) return false;
        if (v.dias !== undefined && v.dias > 7) return false;
        const okPlat = (filtroPlat === "todas") || (v.plat === filtroPlat);
        const okReg = (filtroReg === "todas") || (v.reg === filtroReg);
        return okPlat && okReg;
      }});

      if (lista.length === 0) {{
        container.innerHTML = `<div class="p-6 text-center text-sm text-[var(--muted-foreground)] bg-[var(--background)] border border-[var(--border)] rounded-xl">Nenhuma vaga não lida (≤ 7 dias) neste filtro. Clique em <strong>Varredura Ao Vivo</strong> ou altere os filtros acima.</div>`;
        return;
      }}

      lista.forEach(v => {{
        let platColor = "bg-blue-500/15 text-blue-300 border-blue-500/30";
        if (v.plat === "Banco de Talentos (Construtora)") {{
          platColor = "bg-emerald-500/15 text-emerald-300 border-emerald-500/30";
        }} else if (v.plat === "Indeed") {{
          platColor = "bg-indigo-500/15 text-indigo-300 border-indigo-500/30";
        }} else if (v.plat === "Gupy") {{
          platColor = "bg-cyan-500/15 text-cyan-300 border-cyan-500/30";
        }} else if (v.plat === "Publicação LinkedIn") {{
          platColor = "bg-purple-500/15 text-purple-300 border-purple-500/30";
        }}

        const safeId = String(v.id).replace(/'/g, "");
        const safeUrl = String(v.url || "").replace(/'/g, "");

        const emailBtn = v.email
          ? `<button type="button" onclick="enviarParaRascunhoGmail('${{safeId}}', this)" class="px-3.5 py-1.5 rounded-lg text-xs font-bold bg-cyan-600 hover:bg-cyan-500 text-white shadow-md flex items-center gap-1.5 transition-all cursor-pointer"><span>✉️</span> E-mail com PDF Anexo (1 Toque)</button>`
          : "";

        const portalBtn = v.plat === "Banco de Talentos (Construtora)"
          ? `<a href="${{v.url}}" target="_blank" onclick="registrarCliqueVaga('${{safeId}}', '${{safeUrl}}')" class="px-3.5 py-1.5 rounded-lg text-xs font-bold bg-emerald-600 hover:bg-emerald-500 text-white shadow-md flex items-center gap-1.5 transition-all"><span>🏢</span> Trabalhe Conosco Oficial ↗</a>`
          : `<a href="${{v.url}}" target="_blank" onclick="registrarCliqueVaga('${{safeId}}', '${{safeUrl}}')" class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-blue-600 text-white hover:bg-blue-500 transition-colors">Abrir no ${{v.plat.split(' ')[0]}} ↗</a>`;

        const card = document.createElement("div");
        card.className = "bg-[var(--background)] border border-[var(--border)] rounded-xl p-4 hover:border-blue-500/40 transition-all";
        card.innerHTML = `
          <div class="flex flex-col md:flex-row md:items-center justify-between gap-2">
            <div>
              <div class="flex flex-wrap items-center gap-2 mb-1">
                <span class="px-2 py-0.5 rounded text-xs font-bold border ${{platColor}}">${{v.plat}}</span>
                <span class="px-2 py-0.5 rounded text-xs font-semibold bg-[var(--card)] border border-[var(--border)]">${{v.regLabel}}</span>
                <span class="px-2 py-0.5 rounded text-xs font-bold bg-emerald-500/20 text-emerald-300">🕒 ${{v.recencia}}</span>
                <span class="px-2 py-0.5 rounded text-xs font-bold bg-blue-500/20 text-blue-300">Afinidade: ${{v.score}}%</span>
              </div>
              <h4 class="font-bold text-base text-[var(--foreground)]">${{v.titulo}} <span class="text-blue-400 font-semibold">@ ${{v.empresa}}</span></h4>
              <p class="text-xs text-[var(--muted-foreground)] mt-0.5">📍 ${{v.local}} &nbsp;|&nbsp; 📄 Anexar: <strong>${{v.pdf}}</strong></p>
            </div>
            <div class="flex flex-wrap items-center gap-2 shrink-0 mt-2 md:mt-0">
              ${{emailBtn}}
              <button onclick="verCarta('${{safeId}}')" class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-[var(--card)] border border-[var(--border)] hover:bg-blue-600 hover:text-white transition-colors cursor-pointer">
                Ver Carta
              </button>
              ${{portalBtn}}
              <button onclick="registrarCliqueVaga('${{safeId}}', '${{safeUrl}}')" title="Marcar como já vista e ocultar" class="px-2.5 py-1.5 rounded-lg text-xs font-semibold bg-[var(--card)] border border-[var(--border)] text-[var(--muted-foreground)] hover:text-rose-400 cursor-pointer">
                ✕ Já vi
              </button>
            </div>
          </div>
          <p class="text-xs text-[var(--muted-foreground)] mt-2">${{v.resumo}}</p>
          <p class="text-xs text-emerald-400/90 mt-1"><strong>Por que se candidatar:</strong> ${{v.motivo}}</p>
        `;
        container.appendChild(card);
      }});
    }}

    function verCarta(id) {{
      const v = VAGAS.find(x => String(x.id) === String(id));
      if (!v) return;
      const box = document.getElementById("carta-box");
      box.classList.remove("hidden");
      document.getElementById("carta-titulo").textContent = `Carta de Apresentação: ${{v.titulo}} (${{v.empresa}})`;
      document.getElementById("carta-pdf-indicado").textContent = `Anexar o currículo: ${{v.pdf}}`;

      let locMsg = "";
      if (v.reg === "fortaleza") {{
        locMsg = "Resido atualmente em Eusébio/CE, com disponibilidade imediata para atuação presencial em Fortaleza, Região Metropolitana e eixo do Pecém.";
      }} else if (v.reg === "caruaru") {{
        locMsg = `Estou em processo de mudança planejada para Caruaru/PE, com disponibilidade imediata para atuação presencial em ${{v.local.split('(')[0].trim()}} e em todo o Agreste e eixo da BR-232.`;
      }} else {{
        locMsg = "Conto com estrutura completa para atuação remota imediata e disponibilidade para viagens técnicas sempre que necessário.";
      }}

      const pdfUrl = `${{GITHUB_PAGES_BASE}}/pdf/${{encodeURIComponent(v.pdf)}}`;
      ultimoPdfUrl = pdfUrl;
      const texto = `Assunto: Candidatura: ${{v.titulo}} - Denilson Barbosa (Engenheiro Civil)\\n\\nPrezada equipe de seleção da ${{v.empresa}},\\n\\nEnvio meu currículo para avaliação na oportunidade de ${{v.titulo}}.\\n\\nSou Engenheiro Civil graduado pela UFERSA, com pós-graduação em Construção Civil e MBA em Projetos de Instalações Prediais pelo IPOG. Nos últimos cinco anos, atuei diretamente com engenharia de custos, planejamento físico-financeiro e gestão de obras públicas e privadas.\\n\\nAtualmente, como Engenheiro Orçamentista na SS&B Construtora, estruturei um banco próprio com mais de 250 composições de custos unitários (CPUs) e conduzi a revisão técnica e tributária de um orçamento de R$ 60 milhões, gerando uma redução real de R$ 1,2 milhão que viabilizou o fechamento do contrato. Antes disso, exerci o cargo de Diretor de Engenharia na Prefeitura de Mossoró, coordenando equipes multidisciplinares, medições e compatibilização de projetos em obras hospitalares e educacionais, onde liderei uma revisão estrutural de emergência que evitou perdas estimadas em 10% do custo da obra.\\n\\n${{locMsg}}\\n\\n📄 Link direto para download do currículo completo em PDF:\\n${{pdfUrl}}\\n\\nO currículo detalha minha experiência com AutoCAD, Revit (BIM), MS Project, Eberick e bases referenciais de preços (SINAPI, SICRO e composições próprias). Fico à disposição para uma entrevista.\\n\\nAtenciosamente,\\n\\nMarcos Denílson Barbosa dos Santos (Denilson Barbosa)\\nEngenheiro Civil | CREA Ativo\\n(88) 9627-1246 | denilsonb20@gmail.com\\nlinkedin.com/in/denilsonbarbosasantos`;

      document.getElementById("carta-texto").value = texto;
      box.scrollIntoView({{ behavior: "smooth" }});
    }}

    function copiarCarta() {{
      const ta = document.getElementById("carta-texto");
      ta.select();
      document.execCommand("copy");
    }}

    function sincronizarLinksPdf() {{
      const bLink = document.getElementById("bookmarklet-link");
      if (bLink) {{
        bLink.href = BOOKMARKLET_CODE;
      }}

      const mapIds = {{
        "dl-for-orc": "Curriculo_Denilson_Barbosa_Orcamentos_Planejamento_Fortaleza_CE.pdf",
        "dl-for-obr": "Curriculo_Denilson_Barbosa_Gestao_Obras_Projetos_Fortaleza_CE.pdf",
        "dl-car-orc": "Curriculo_Denilson_Barbosa_Orcamentos_Planejamento_Caruaru_PE.pdf",
        "dl-car-obr": "Curriculo_Denilson_Barbosa_Gestao_Obras_Projetos_Caruaru_PE.pdf"
      }};
      Object.entries(mapIds).forEach(([id, fname]) => {{
        const el = document.getElementById(id);
        if (el) el.href = IS_GITHUB_PAGES ? `./pdf/${{fname}}` : `${{API_BASE}}/pdf/${{fname}}`;
      }});
    }}

    function mesclarVagasApi(listaApi) {{
      if (!Array.isArray(listaApi) || !listaApi.length) return;
      const urlsExistentes = new Set(VAGAS.map(v => v.url));

      listaApi.forEach((item, i) => {{
        const dias = item.dias_atras !== undefined ? Number(item.dias_atras) : 3;
        if (dias > 7) return;
        if (!item.url || urlsExistentes.has(item.url)) return;
        urlsExistentes.add(item.url);

        const platRaw = item.plataforma || "LinkedIn Vagas";
        let plat = "LinkedIn Vagas";
        if (platRaw.includes("Mural Construtora")) plat = "Mural Construtora (RH)";
        else if (platRaw.includes("Gupy")) plat = "Gupy";
        else if (platRaw.includes("Indeed")) plat = "Indeed";
        else if (platRaw.includes("Publicação")) plat = "Publicação LinkedIn";

        const regRaw = (item.categoria_geografica || item.regiao_alvo || "").toLowerCase();
        let reg = "remoto";
        let regLabel = item.categoria_geografica || "Remoto Brasil";
        if (regRaw.includes("fortaleza") || (item.local || "").toLowerCase().includes("ce")) {{
          reg = "fortaleza";
        }} else if (regRaw.includes("caruaru") || regRaw.includes("pe") || (item.local || "").toLowerCase().includes("pe")) {{
          reg = "caruaru";
        }}

        VAGAS.push({{
          id: item.id || `api_${{i}}`,
          plat: plat,
          reg: reg,
          regLabel: regLabel,
          dias: dias,
          recencia: `Há ${{dias}} dia(s) (${{item.data_publicacao || 'Recente'}})`,
          score: item.score_afinidade || item.afinidade_estimada || 88,
          titulo: item.titulo || "Vaga Engenharia Civil",
          empresa: item.empresa || "Empresa / Construtora",
          local: item.local || regLabel,
          pdf: item.curriculo_recomendado || "Curriculo_Denilson_Barbosa_Orcamentos_Planejamento_Fortaleza_CE.pdf",
          email: item.email_direto || "",
          url: item.url,
          resumo: (item.descricao || item.trecho || `Oportunidade mapeada em ${{plat}} para ${{item.local || regLabel}}.`).slice(0, 260),
          motivo: `Publicada há ${{dias}} dia(s) • Capturada na varredura ao vivo.`
        }});
      }});

      atualizarPlacar();
      renderVagas();
    }}

    async function carregarDadosServidor() {{
      try {{
        // Sincronização bidirecional de vagas descartadas:
        // No celular (GitHub Pages), busca ./vagas_clicadas.json; no PC, busca /api/clicadas
        const clicadasUrl = IS_GITHUB_PAGES ? `./vagas_clicadas.json?t=${{Date.now()}}` : `${{API_BASE}}/api/clicadas`;
        try {{
          const rClic = await fetch(clicadasUrl);
          if (rClic.ok) {{
            const dClic = await rClic.json();
            (dClic.ids || []).forEach(x => clicadasSet.add(String(x)));
            (dClic.urls || []).forEach(x => clicadasSet.add(String(x)));
            salvarClicadasLocal();
          }}
        }} catch (e) {{}}

        const endpoint = IS_GITHUB_PAGES ? `./vagas_mapeadas.json?t=${{Date.now()}}` : `${{API_BASE}}/api/vagas`;
        const res = await fetch(endpoint);
        if (!res.ok) return;
        const data = await res.json();
        if (data.vagas) mesclarVagasApi(data.vagas);
        const badge = document.getElementById("api-badge");
        if (badge) {{
          const vis = VAGAS.filter(v => !foiClicada(v) && (v.dias === undefined || v.dias <= 7)).length;
          badge.textContent = `Ativo (${{vis}} vagas não lidas ≤ 7d)`;
          badge.className = "inline-block px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-500/15 text-emerald-300 border border-emerald-500/30";
        }}
      }} catch (e) {{}}
    }}

    async function dispararScanPainel() {{
      const btn = document.getElementById("btn-live-scan");
      const txt = document.getElementById("txt-live-scan");
      const wrap = document.getElementById("scan-progress-wrap");
      const bar = document.getElementById("scan-progress-bar");
      const msg = document.getElementById("scan-progress-msg");
      const pct = document.getElementById("scan-progress-pct");
      const badge = document.getElementById("api-badge");

      btn.disabled = true;
      btn.classList.add("opacity-75");
      txt.textContent = "Varrendo vagas de até 7 dias...";
      wrap.classList.remove("hidden");

      if (IS_GITHUB_PAGES) {{
        bar.style.width = "60%";
        pct.textContent = "60%";
        msg.textContent = "Recarregando vagas atualizadas pelo GitHub Actions (≤ 7 dias)...";
        await carregarDadosServidor();
        bar.style.width = "100%";
        pct.textContent = "100%";
        const vis = VAGAS.filter(v => !foiClicada(v)).length;
        msg.textContent = `Lista sincronizada! ${{vis}} vagas não lidas (≤ 7 dias) em exibição.`;
        btn.disabled = false;
        btn.classList.remove("opacity-75");
        txt.textContent = "Varredura Ao Vivo (≤ 7 Dias)";
        return;
      }}

      let p = 15;
      const etapas = [
        "Consultando murais de construtoras locais (BSPAR, Colmeia, C. Rolim, CP Construção)...",
        "Buscando vagas recentes no Indeed Brasil (Fortaleza, Caruaru e Remoto)...",
        "Varrendo LinkedIn Vagas e Publicações recentes (últimos 7 dias)...",
        "Ocultando vagas já clicadas e sincronizando...",
        "Calculando score de afinidade e currículo ideal..."
      ];
      let idx = 0;
      const timer = setInterval(() => {{
        if (p < 92) p += 8;
        bar.style.width = p + "%";
        pct.textContent = p + "%";
        msg.textContent = etapas[idx % etapas.length];
        idx++;
      }}, 2000);

      try {{
        await fetch(`${{API_BASE}}/api/scan`);
        let checks = 0;
        while (checks < 35) {{
          await new Promise(r => setTimeout(r, 2000));
          checks++;
          const rStatus = await fetch(`${{API_BASE}}/api/vagas`);
          if (!rStatus.ok) continue;
          const dStatus = await rStatus.json();
          const st = dStatus.scan_state || {{}};
          if (st.progress_msg) msg.textContent = st.progress_msg;
          if (!st.scanning) {{
            clearInterval(timer);
            bar.style.width = "100%";
            pct.textContent = "100%";
            if (dStatus.vagas) mesclarVagasApi(dStatus.vagas);
            const dt = dStatus.atualizado_em || st.last_scan || "agora";
            const vis = VAGAS.filter(v => !foiClicada(v)).length;
            msg.textContent = `Varredura concluída (${{dt}})! ${{vis}} vagas inéditas (≤ 7 dias) prontas.`;
            if (badge) badge.textContent = `Atualizado (${{dt}})`;
            break;
          }}
        }}
      }} catch (e) {{
        clearInterval(timer);
        msg.textContent = "Servidor local offline. Recarregando dados armazenados.";
      }} finally {{
        btn.disabled = false;
        btn.classList.remove("opacity-75");
        txt.textContent = "Varredura Ao Vivo (≤ 7 Dias)";
      }}
    }}

    let deferredPrompt = null;
    window.addEventListener("beforeinstallprompt", (e) => {{
      e.preventDefault();
      deferredPrompt = e;
    }});

    async function instalarAppCelular() {{
      if (deferredPrompt) {{
        deferredPrompt.prompt();
        const choice = await deferredPrompt.userChoice;
        if (choice.outcome === "accepted") {{
          deferredPrompt = null;
          return;
        }}
      }}
      const box = document.getElementById("pwa-help-box");
      if (box) {{
        box.classList.remove("hidden");
        box.scrollIntoView({{ behavior: "smooth" }});
      }}
    }}

    if ("serviceWorker" in navigator) {{
      navigator.serviceWorker.register("./sw.js").catch(() => {{}});
    }}

    let ultimasTagsAts = [];

    function toggleAnalisadorBox() {{
      const box = document.getElementById("analisador-box");
      if (box) {{
        box.classList.toggle("hidden");
        if (!box.classList.contains("hidden")) {{
          box.scrollIntoView({{ behavior: "smooth" }});
        }}
      }}
    }}

    function copiarTextoDireto(tipo) {{
      let texto = "";
      if (tipo === "resumo") {{
        texto = document.getElementById("res-resumo-gupy").value || "";
      }} else if (tipo === "tags") {{
        texto = ultimasTagsAts.join(", ");
      }}
      if (!texto) return;
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(texto);
      }} else {{
        const ta = document.createElement("textarea");
        ta.value = texto;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
      }}
      alert(tipo === "resumo" ? "Resumo copiado! Cole no seu perfil da Gupy ou LinkedIn." : "Palavras-chave copiadas!");
    }}

    async function analisarLinkVaga() {{
      const url = (document.getElementById("inp-vaga-url").value || "").trim();
      const textoManual = (document.getElementById("inp-vaga-texto-manual").value || "").trim();
      const tituloManual = (document.getElementById("inp-vaga-titulo-manual").value || "").trim();
      const empresaManual = (document.getElementById("inp-vaga-empresa-manual").value || "").trim();
      const btn = document.getElementById("btn-rodar-analise");
      const errBox = document.getElementById("analisador-erro");
      const resBox = document.getElementById("analisador-resultado");

      errBox.classList.add("hidden");
      resBox.classList.add("hidden");

      if (!url && textoManual.length < 50) {{
        errBox.textContent = "Cole o link da vaga ou a descrição completa para analisar.";
        errBox.classList.remove("hidden");
        return;
      }}

      btn.disabled = true;
      btn.innerHTML = "<span>⏳</span> Analisando vaga e gerando PDF...";

      try {{
        const apiBase = obterApiEmailBase();
        const r = await fetch(`${{apiBase}}/api/analisar_vaga`, {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{
            url,
            texto_manual: textoManual,
            titulo_manual: tituloManual,
            empresa_manual: empresaManual
          }})
        }});
        const d = await r.json();
        if (!r.ok || !d.ok) {{
          errBox.textContent = d.error || "Não foi possível ler a vaga automaticamente.";
          errBox.classList.remove("hidden");
          if (d.needs_text) {{
            document.getElementById("analisador-manual-wrap").classList.remove("hidden");
          }}
          return;
        }}

        document.getElementById("res-vaga-score").textContent = `${{d.score}}% Compatível`;
        document.getElementById("res-vaga-local").textContent = `${{d.local || ""}}${{d.modalidade ? " • " + d.modalidade : ""}}`;
        document.getElementById("res-vaga-titulo").textContent = d.titulo || "Vaga";
        document.getElementById("res-vaga-empresa").textContent = d.empresa || "";

        const pdfHref = `${{apiBase}}/pdf/${{encodeURIComponent(d.pdf_name)}}`;
        const btnPdf = document.getElementById("btn-baixar-pdf-vaga");
        btnPdf.href = pdfHref;
        btnPdf.setAttribute("download", d.pdf_name);

        const ulPontos = document.getElementById("res-pontos-fortes");
        ulPontos.innerHTML = (d.pontos_fortes || []).map(p => `<li>${{p}}</li>`).join("");

        ultimasTagsAts = d.tags_ats || [];
        const divTags = document.getElementById("res-tags-ats");
        divTags.innerHTML = ultimasTagsAts.map(t => `<span class="px-2 py-0.5 rounded bg-cyan-500/15 border border-cyan-500/30 text-cyan-200 text-[11px] font-semibold">${{t}}</span>`).join("");

        document.getElementById("res-resumo-gupy").value = d.resumo_gupy || "";

        const ulDicas = document.getElementById("res-dicas-plataforma");
        ulDicas.innerHTML = (d.dicas_plataforma || []).map(x => `<li>${{x}}</li>`).join("");

        resBox.classList.remove("hidden");
      }} catch (e) {{
        errBox.textContent = "Servidor local offline ou inacessível nesta rede. Abra pelo endereço local do PC (http://127.0.0.1:3456) para gerar o PDF.";
        errBox.classList.remove("hidden");
      }} finally {{
        btn.disabled = false;
        btn.innerHTML = "<span>🔍</span> Analisar e Gerar PDF";
      }}
    }}

    sincronizarLinksPdf();
    atualizarPlacar();
    renderVagas();
    carregarDadosServidor();
    verificarStatusGmail();
  </script>
</body>
</html>
"""

p1 = os.path.join(BASE_DIR, "painel_vagas_caruaru.html")
p2 = os.path.join(BASE_DIR, "index.html")

for p in (p1, p2):
    with open(p, "w", encoding="utf-8") as f:
        f.write(HTML_CONTENT)

if os.path.exists(ARTIFACT_DIR):
    try:
        p3 = os.path.join(ARTIFACT_DIR, "painel_vagas_caruaru.html")
        with open(p3, "w", encoding="utf-8") as f:
            f.write(HTML_CONTENT)
    except Exception:
        pass

print(f"Painel gerado com sucesso com {len(vagas_js)} vagas de no máximo 7 dias!")
