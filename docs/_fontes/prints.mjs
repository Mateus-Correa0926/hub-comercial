// Tira prints das telas do Hub Comercial (sistema rodando em localhost:8080).
// Uso: node prints.mjs <pasta-saida>
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import os from 'node:os';

const SAIDA = process.argv[2];
mkdirSync(SAIDA, { recursive: true });
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORTA = 9333, BASE = 'http://localhost:8080';
const perfil = join(os.tmpdir(), 'chrome-prints-' + Date.now());
const ch = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${PORTA}`, `--user-data-dir=${perfil}`, '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' });
const espera = ms => new Promise(r => setTimeout(r, ms));

let alvo;
for (let i = 0; i < 40 && !alvo; i++) {
  await espera(250);
  try { alvo = (await (await fetch(`http://127.0.0.1:${PORTA}/json/list`)).json()).find(t => t.type === 'page'); } catch {}
}
const ws = new WebSocket(alvo.webSocketDebuggerUrl);
await new Promise(r => ws.onopen = r);
let id = 0; const pend = new Map(); const eventos = [];
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } else eventos.push(d); };
const cmd = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const avalia = async expr => (await cmd('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })).result?.result?.value;

await cmd('Page.enable');
await cmd('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1.5, mobile: false });
async function vai(url) {
  await cmd('Page.navigate', { url: BASE + url });
  for (let i = 0; i < 60; i++) { await espera(150); if (await avalia('document.readyState') === 'complete') break; }
  await avalia('document.fonts.ready.then(()=>1)');
  await espera(900);   // animações dos gráficos
}
async function foto(nome, inteira = false) {
  let clip;
  if (inteira) {
    const h = Math.min(await avalia('document.documentElement.scrollHeight'), 2600);
    clip = { x: 0, y: 0, width: 1440, height: h, scale: 1 };
    await cmd('Emulation.setDeviceMetricsOverride', { width: 1440, height: h, deviceScaleFactor: 1.5, mobile: false });
    await espera(700);
  }
  const r = await cmd('Page.captureScreenshot', { format: 'png', ...(clip ? { clip, captureBeyondViewport: true } : {}) });
  writeFileSync(join(SAIDA, nome + '.png'), Buffer.from(r.result.data, 'base64'));
  if (inteira) await cmd('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1.5, mobile: false });
  console.log('ok', nome);
}
async function entra(login) {
  await vai('/login');
  await avalia(`(()=>{const f=document.querySelector('form');f.username.value='${login}';f.password.value='123456';f.submit();})()`);
  await espera(1800);
}

// telas públicas
await vai('/login'); await foto('t01_login');
await vai('/cadastro'); await foto('t02_cadastro');
await vai('/esqueci-senha'); await foto('t03_esqueci_senha');

// gestor
await entra('gestor');
await vai('/'); await foto('t04_visao_geral_gestor', true);
await vai('/clientes'); await foto('t05_crud_clientes_lista');
const idCli = await avalia(`(document.querySelector('a[href*="/clientes/"][href$="/editar"]')||{}).getAttribute?.('href')`);
if (idCli) { await vai(idCli); await foto('t06_crud_clientes_form'); }
await vai('/pedidos'); await foto('t07_pedidos_lista');
const idPed = await avalia(`[...document.querySelectorAll('a[href^="/pedidos/"]')].map(a=>a.getAttribute('href')).find(h=>/\\/pedidos\\/\\d+$/.test(h))`);
if (idPed) { await vai(idPed); await foto('t08_pedido_detalhe'); }
await vai('/pedidos/novo'); await foto('t09_pedido_novo');
await vai('/acao'); await foto('t10_acao');
await vai('/analises/ciclo'); await foto('t11_ciclo');
await vai('/analises/previsibilidade'); await foto('t12_previsibilidade');
await vai('/analises/funil'); await foto('t13_funil');
await vai('/analises/metas'); await foto('t14_metas');
await vai('/analises/abc'); await foto('t15_curva_abc');
await vai('/produtos'); await foto('t16_produtos');
await vai('/carteira'); await foto('t17_carteira');
await vai('/usuarios'); await foto('t18_usuarios');
await vai('/auditoria'); await foto('t19_auditoria');
await vai('/perfil'); await foto('t20_perfil');
// menu recolhido
await avalia(`document.querySelector('.recolhe').click()`); await espera(600);
await vai('/'); await foto('t21_menu_recolhido');
await avalia(`document.querySelector('.recolhe').click()`); await espera(400);

// representante (RCA): vê só a própria carteira, sem menu de gestão
await avalia(`fetch('/logout',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:'_csrf='+encodeURIComponent(document.querySelector('input[name=_csrf]').value)})`);
await espera(800);
await entra('ana');
await vai('/'); await foto('t22_visao_geral_rca');
await vai('/usuarios'); await foto('t23_rca_acesso_negado');

ws.close(); ch.kill();
