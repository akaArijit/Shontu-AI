// This script is used by Playwright's webServer option to launch the MFD Dashboard servers
// It sets up the proper environment and spawns the servers

const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

// Configuration
const PROJECT_ROOT = path.join(__dirname, '..');
const API_DIR = path.join(PROJECT_ROOT, 'apps', 'api');
const WEB_DIR = path.join(PROJECT_ROOT, 'apps', 'web');
const LOGS_DIR = path.join(PROJECT_ROOT, 'logs');
const API_KEY = 'mfd_local_dev_key_12345678901234567890123456789012';
const API_URL = 'http://127.0.0.1:8000';
const FRONTEND_URL = 'http://localhost:3000';
const API_HEALTH_URL = `${API_URL}/api/v1/health`;

// Ensure logs directory exists
if (!fs.existsSync(LOGS_DIR)) {
    fs.mkdirSync(LOGS_DIR, { recursive: true });
}

// Log files
const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
const BACKEND_LOG = path.join(LOGS_DIR, `backend-${timestamp}.log`);
const FRONTEND_LOG = path.join(LOGS_DIR, `frontend-${timestamp}.log`);

// Function to check if a port is in use
function testPortInUse(port) {
    return new Promise((resolve) => {
        const net = require('net');
        const server = net.createServer()
            .once('error', () => resolve(true))
            .once('listening', () => {
                server.close();
                resolve(false);
            })
            .listen(port);
    });
}

// Function to wait for HTTP endpoint to be healthy
async function waitForHealth(url, name, maxAttempts = 20, delaySeconds = 3, headers = {}) {
    console.log(`[INFO] Waiting for ${name} to be ready...`);
    
    for (let i = 1; i <= maxAttempts; i++) {
        try {
            const response = await fetch(url, {
                method: 'GET',
                headers: headers,
                signal: AbortSignal.timeout(5000)
            });
            if (response.ok) {
                console.log(`[SUCCESS] ${name} is healthy`);
                return true;
            }
        } catch (error) {
            // Ignore errors, retry
        }
        console.log(`[INFO] Waiting for ${name}... (attempt ${i}/${maxAttempts})`);
        await new Promise(resolve => setTimeout(resolve, delaySeconds * 1000));
    }
    
    console.log(`[WARNING] ${name} health check timed out after ${maxAttempts * delaySeconds} seconds`);
    return false;
}

async function main() {
    // Ensure logs directory exists
    const LOGS_DIR = path.join(PROJECT_ROOT, 'logs');
    if (!fs.existsSync(LOGS_DIR)) {
        fs.mkdirSync(LOGS_DIR, { recursive: true });
    }

    // Check and start backend
    console.log('[INFO] Checking backend API on port 8000...');
    const backendInUse = await testPortInUse(8000);
    
    let backendProcess = null;
    if (backendInUse) {
        console.log('[INFO] Backend already running on port 8000');
    } else {
        console.log('[INFO] Starting backend API on port 8000...');
        
        const backendLogStream = fs.createWriteStream(BACKEND_LOG, { flags: 'a' });
        
        // Use the full path to python from the venv
        const pythonPath = path.join(PROJECT_ROOT, '..', '.venv', 'Scripts', 'python.exe');
        
        backendProcess = spawn('cmd.exe', [
            '/c', 
            `cd /d "${API_DIR}" && "${pythonPath}" -m uvicorn src.mfd_dashboard.main:app --host 0.0.0.0 --port 8000`
        ], {
            cwd: API_DIR,
            stdio: ['ignore', 'pipe', 'pipe'],
            windowsHide: true,
            env: { ...process.env, PYTHONPATH: API_DIR }
        });
        
        backendProcess.stdout.pipe(fs.createWriteStream(BACKEND_LOG, { flags: 'a' }));
        backendProcess.stderr.pipe(fs.createWriteStream(BACKEND_LOG, { flags: 'a' }));
        
        console.log(`[INFO] Backend process started (PID: ${backendProcess.pid}), logging to: ${BACKEND_LOG}`);
    }

    // Check and start frontend
    console.log('[INFO] Checking frontend on port 3000...');
    const frontendInUse = await testPortInUse(3000);
    
    let frontendProcess = null;
    if (frontendInUse) {
        console.log('[INFO] Frontend already running on port 3000');
    } else {
        console.log('[INFO] Starting frontend dev server on port 3000...');
        
        frontendProcess = spawn('cmd.exe', [
            '/c', 
            `cd /d "${WEB_DIR}" && npm run dev`
        ], {
            cwd: WEB_DIR,
            stdio: ['ignore', 'pipe', 'pipe'],
            windowsHide: true,
            env: { ...process.env, NEXT_PUBLIC_API_KEY: 'mfd_local_dev_key_12345678901234567890123456789012' }
        });
        
        frontendProcess.stdout.pipe(fs.createWriteStream(FRONTEND_LOG, { flags: 'a' }));
        frontendProcess.stderr.pipe(fs.createWriteStream(FRONTEND_LOG, { flags: 'a' }));
        
        console.log(`[INFO] Frontend process started (PID: ${frontendProcess.pid}), logging to: ${FRONTEND_LOG}`);
    }

    // Wait for backend health
    const backendHealthy = await waitForHealth(
        'http://127.0.0.1:8000/api/v1/health', 
        'Backend API', 
        20, 
        3, 
        { 'X-API-Key': 'mfd_local_dev_key_12345678901234567890123456789012' }
    );

    // Wait for frontend
    const frontendHealthy = await waitForHealth(
        'http://localhost:3000', 
        'Frontend', 
        20, 
        3
    );

    // Open browser if both are healthy
    if (backendHealthy && frontendHealthy) {
        console.log('');
        console.log('[SUCCESS] MFD Dashboard is running!');
        console.log('');
        console.log('Backend API:  http://127.0.0.1:8000');
        console.log('Frontend:     http://localhost:3000');
        console.log('API Docs:     http://127.0.0.1:8000/docs');
        console.log('');
        
        console.log('Opening dashboard in browser...');
        // Open browser
        const open = require('child_process').spawn;
        open('cmd.exe', ['/c', 'start', 'http://localhost:3000'], { detached: true, stdio: 'ignore' });
        
        // Keep the process alive
        console.log('MFD Dashboard is running. Press Ctrl+C to stop servers...');
        
        // Handle shutdown
        process.on('SIGINT', async () => {
            console.log('\n[INFO] Stopping servers...');
            if (backendProcess) {
                backendProcess.kill();
            }
            if (frontendProcess) {
                frontendProcess.kill();
            }
            process.exit(0);
        });
    } else {
        console.log('[ERROR] Failed to start one or both services');
        console.log(`Check logs in: ${LOGS_DIR}`);
        process.exit(1);
    }
}

main().catch(console.error);