import * as vscode from 'vscode';
import * as path from 'path';
import * as fs from 'fs';
import * as child_process from 'child_process';
import * as https from 'https';
import * as url from 'url';
import { LanguageClient } from 'vscode-languageclient/node';
import * as os from "os";

let client;

const REPO_OWNER = "bellosprojects";
const REPO_NAME = "Heza-Lang";
const MAX_REDIRECTS = 5;

function followRedirects(downloadUrl, redirectCount = 0) {
    return new Promise((resolve, reject) => {
        if (redirectCount > MAX_REDIRECTS) {
            return reject(new Error('Demasiadas redirecciones.'));
        }

        const options = {
            method: 'GET',
            headers: { 'User-Agent': 'VSCode-Heza-Extension' }
        };

        https.get(downloadUrl, options, (response) => {
            const status = response.statusCode || 0;
            if (status >= 300 && status < 400 && response.headers.location) {
                const location = response.headers.location;
                const nextUrl = location.startsWith('http') ? location : url.resolve(downloadUrl, location);
                console.log(`Redirigiendo a: ${nextUrl}`);
                followRedirects(nextUrl, redirectCount + 1).then(resolve, reject);
            } else if (status === 200) {
                resolve(downloadUrl);
            } else {
                reject(new Error(`Código de estado HTTP ${status} al intentar descargar.`));
            }
        }).on('error', reject);
    });
}

function checkHezaInstalled() {
    return new Promise((resolve) => {
        const command = process.platform === 'win32' ? 'where heza' : 'which heza';

        child_process.exec(command, (error) => {
            resolve(!error);
        });
    });
}

async function getHezaSetupDownloadUrl() {
    return new Promise((resolve, reject) => {
        const options = {
            hostname: 'api.github.com',
            path: `/repos/${REPO_OWNER}/${REPO_NAME}/releases/latest`,
            headers: {
                'User-Agent': 'VSCode-Heza-Extension'
            }
        };

        const req = https.get(options, (res) => {
            let data = '';
            res.on('data', chunk => data += chunk);
            res.on('end', () => {
                try {
                    const json = JSON.parse(data);
                    const assets = json.assets || [];

                    const asset = assets.find(a => 
                        a.name && a.name.toLowerCase().includes('windows') && a.name.endsWith('.exe')
                    );

                    if(asset && asset.browser_download_url){
                        console.log(`URL encontrada: ${asset.browser_download_url}`);
                        resolve(asset.browser_download_url);
                    } else {
                        reject(new Error('No se encontro un ejecutable para Windows en la ultima release.'));
                    }
                } catch (e) {
                    reject(new Error('Error al parsear la respuesta de GitHub: ' + e.message));
                }
            });
        });

        req.on('error', (e) => {
            reject(new Error('Error al conectar con GitHub: ' + e.message));
        });

        req.end();
    });
}

async function downloadHezaSetup(context) {
    const storagePath = context.globalStoragePath;
    const hezaDir = path.join(storagePath, 'heza');
    const setupPath = path.join(hezaDir, 'HezaSetup-Windows.exe');

    if(!fs.existsSync(hezaDir)) {
        fs.mkdirSync(hezaDir, { recursive: true });
    }

    if(fs.existsSync(setupPath)) {
        return setupPath;
    }

    const downloadUrl = await getHezaSetupDownloadUrl();
    const finalURL = await followRedirects(downloadUrl);

    return new Promise((resolve, reject) => {
        const file = fs.createWriteStream(setupPath);
        https.get(finalURL, (response) => {
            response.pipe(file);
            file.on('finish', () => {
                file.close();
                resolve(setupPath);
            });
            file.on('error', (e) => {
                fs.unlink(setupPath, () => {});
                reject(new Error('Error al escribir el archivo: ' + e.message));
            });
        }).on('error', (e) => {
            fs.unlink(setupPath, () => {});
            reject(new Error('Error al descargar: ' + e.message));
        });
    });
}

function runInstaller(setupPath) {
    return new Promise((resolve, _) => {
        const child = child_process.spawn(setupPath, [], {
            detached: true,
            stdio: 'ignore'
        });
        child.unref();

        resolve();
    });
}

export function activate(context) {
    console.log('¡Iniciando activación de la extensión Heza!');

    const SUB_MAP = {
        '0': '₀', '1': '₁', '2': '₂', '3': '₃', '4': '₄',
        '5': '₅', '6': '₆', '7': '₇', '8': '₈', '9': '₉',
        'a': 'ₐ', 'e': 'ₑ', 'o': 'ₒ', 'x': 'ₓ', 'h': 'ₕ',
        'k': 'ₖ', 'l': 'ₗ', 'm': 'ₘ', 'n': 'ₙ', 'p': 'ₚ',
        's': 'ₛ', 't': 'ₜ', 'i': 'ᵢ', 'r': 'ᵣ', 'u': 'ᵤ', 'v': 'ᵥ'
    };

    const SUPER_MAP = {
        '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴',
        '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹',
        'a': 'ᵃ', 'b': 'ᵇ', 'c': 'ᶜ', 'd': 'ᵈ', 'e': 'ᵉ', 'f': 'ᶠ',
        'g': 'ᵍ', 'h': 'ʰ', 'i': 'ⁱ', 'j': 'ʲ', 'k': 'ᵏ', 'l': 'ˡ',
        'm': 'ᵐ', 'n': 'ⁿ', 'o': 'ᵒ', 'p': 'ᵖ', 'r': 'ʳ', 's': 'ˢ',
        't': 'ᵗ', 'u': 'ᵘ', 'v': 'ᵛ', 'w': 'ʷ', 'x': 'ˣ', 'y': 'ʸ', 'z': 'ᶻ',
        'A': 'ᴬ', 'B': 'ᴮ', 'D': 'ᴰ', 'E': 'ᴱ', 'G': 'ᴳ', 'H': 'ᴴ',
        'I': 'ᴵ', 'J': 'ᴶ', 'K': 'ᴷ', 'L': 'ᴸ', 'M': 'ᴹ', 'N': 'ᴺ',
        'O': 'ᴼ', 'P': 'ᴾ', 'R': 'ᴿ', 'T': 'ᵀ', 'U': 'ᵁ', 'V': 'ⱽ', 'W': 'ᵂ'
    };

    let scriptMode = null; // null | 'sub' | 'super'
    let isApplyingEdit = false;

    const statusBar = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 100);
    context.subscriptions.push(statusBar);

    function setScriptMode(mode) {
        scriptMode = (scriptMode === mode) ? null : mode;
        if (scriptMode === 'sub') {
            statusBar.text = "$(chevron-down) Heza: Subíndice (xₙ)";
            statusBar.show();
        } else if (scriptMode === 'super') {
            statusBar.text = "$(chevron-up) Heza: Superíndice (xⁿ)";
            statusBar.show();
        } else {
            statusBar.hide();
        }
    }

    context.subscriptions.push(
        vscode.commands.registerCommand('heza.toggleSubscript', () => setScriptMode('sub')),
        vscode.commands.registerCommand('heza.toggleSuperscript', () => setScriptMode('super'))
    );

    context.subscriptions.push(
        vscode.workspace.onDidChangeTextDocument(async (event) => {
            if (!scriptMode || isApplyingEdit) return;
            const editor = vscode.window.activeTextEditor;
            if (!editor || event.document !== editor.document || event.document.languageId !== 'heza') {
                return;
            }
            if (event.contentChanges.length !== 1) return;

            const change = event.contentChanges[0];
            const text = change.text;

            if (text.length === 1 && change.rangeLength === 0) {
                const activeMap = scriptMode === 'sub' ? SUB_MAP : SUPER_MAP;
                const mapped = activeMap[text];

                if (mapped) {
                    isApplyingEdit = true;
                    try {
                        const pos = change.range.start;
                        await editor.edit(editBuilder => {
                            editBuilder.replace(new vscode.Range(pos, pos.translate(0, 1)), mapped);
                        }, { undoStopBefore: false, undoStopAfter: false });
                    } finally {
                        isApplyingEdit = false;
                    }
                } else {
                    setScriptMode(null);
                }
            }
        })
    );

        let runSelectedOnly = false;

    const selectionStatusBar = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 99);
    selectionStatusBar.command = 'heza.toggleSelectionOnly';
    context.subscriptions.push(selectionStatusBar);

    function updateSelectionStatusBar(){
        if(runSelectedOnly){
            selectionStatusBar.text = "$(selection) Heza: Solo seleccion";
            selectionStatusBar.tooltip = "Ejecutar solo seleccion activa (click para desactivar)";
            selectionStatusBar.show();
        } else {
            selectionStatusBar.hide();
        }
    }

    context.subscriptions.push(
        vscode.commands.registerCommand('heza.toggleSelectionOnly', () => {
            runSelectedOnly = !runSelectedOnly;
            updateSelectionStatusBar();
            vscode.window.showInformationMessage(
                `Heza: Ejecutar solo seleccion ${runSelectedOnly ? 'activado': 'desactivado'}.`
            );
        })
    );

    let runFileCommand = vscode.commands.registerCommand('heza.runScript', async () => {
        const editor = vscode.window.activeTextEditor;
        if (!editor) {
            vscode.window.showErrorMessage('No hay ningún archivo activo.');
            return;
        }

        const document = editor.document;
        if (document.languageId !== 'heza') {
            vscode.window.showErrorMessage('El archivo activo no es de Heza.');
            return;
        }

        await document.save();

        const filePath = document.uri.fsPath;

        const installed = await checkHezaInstalled();

        if(!installed){
            const answer = await vscode.window.showWarningMessage(
                'El interprete Heza no esta instalado. Es necesario para ejecutar archivos .hz. ¿Quieres descargar el Setup ahora?',
                {
                    modal: true
                },
                'Si'
            );

            if(answer !== 'Si') {
                vscode.window.showErrorMessage('No se puede ejecutar el script sin el interprete Heza.');
                return;
            }

            try {
                let setupPath;
                await vscode.window.withProgress(
                    {
                        location: vscode.ProgressLocation.Notification,
                        title: 'Descargando el instalador de Heza...',
                        cancellable: false
                    },
                    async (progress) => {
                        progress.report({
                            message: 'Obteniendo URL de descarga...'
                        });
                        setupPath = await downloadHezaSetup(context);
                        progress.report({ message: 'Descarga completada'});
                    }
                );

                runInstaller(setupPath);

                await vscode.window.showInformationMessage(
                    'El instalador de Heza se ha iniciado. Por favor, completa la instalacion y luego cierra y vuelve a abrir VS Code para reconocer el Path',
                    { modal: true},
                    "Entendido"
                );

                return;
            } catch (e) {
                vscode.window.showErrorMessage('Error al descargar o instalar Heza: ' + e.message);
                return;
            }
        }

        const tempPrefix = path.join(os.tmpdir(), 'heza-sel-');

        try {
            const entries = fs.readdirSync(os.tmpdir());
            for (const entry of entries) {
                if (entry.startsWith('heza-sel-') && entry.endsWith('.hz')) {
                    const fullTemp = path.join(os.tmpdir(), entry);
                    if (fs.statSync(fullTemp).isFile()) {
                        fs.unlinkSync(fullTemp);
                    }
                }
            }
        } catch (_) {}

        let targetPath = filePath;

        if(runSelectedOnly && !editor.selection.isEmpty) {
            const selectedCode = document.getText(editor.selection);
            const tempFilePath = `${tempPrefix}${process.pid}-${Date.now()}.hz`;
            fs.writeFileSync(tempFilePath, selectedCode, 'utf8');
            targetPath = tempFilePath;
        }

        const terminalName = 'Heza';
        let terminal = vscode.window.terminals.find(t => t.name === terminalName);

        if (!terminal) {
            terminal = vscode.window.createTerminal(terminalName);
        }
        terminal.show();

        const command = `heza "${targetPath}"`;
        terminal.sendText(command);
    });

    context.subscriptions.push(runFileCommand);

    const serverModule = context.asAbsolutePath(path.join('server', 'dist', 'HezaLSP.exe'));

    if (!fs.existsSync(serverModule)) {
        vscode.window.showErrorMessage(
            `No se encontro el ejecutable del servidor Heza: ${serverModule}.`
        );
        return;
    }

    const serverOptions = {
        command: serverModule,
        args: []
    };

    const clientOptions = {
        documentSelector: [{ scheme: 'file', language: 'heza' }],
        synchronize: {
            fileEvents: vscode.workspace.createFileSystemWatcher('**/*.hz')
        },
        trace: 'verbose' 
    };

    client = new LanguageClient(
        'hezaLanguageServer',
        'Heza Language Server',
        serverOptions,
        clientOptions
    );

    client.start();
}

export function deactivate() {
    if (!client) return undefined;
    return client.stop();
}