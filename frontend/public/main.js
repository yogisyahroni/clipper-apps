const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

let mainWindow;
let pythonProcess;

// Function to create the main window
function createWindow() {
    mainWindow = new BrowserWindow({
        width: 1400,
        height: 900,
        minWidth: 1024,
        minHeight: 768,
        webPreferences: {
            nodeIntegration: false,
            contextIsolation: true,
            preload: path.join(__dirname, 'preload.js')
        },
        icon: path.join(__dirname, '../assets/icon.png') // Optional: icon for the app
    });

    // Load the React app (in development, this would be the dev server)
    if (process.env.NODE_ENV === 'development') {
        mainWindow.loadURL('http://localhost:3000');
        mainWindow.webContents.openDevTools();
    } else {
        mainWindow.loadFile(path.join(__dirname, '../build/index.html'));
    }
}

// Function to start the Python backend
function startPythonBackend() {
    // Path to the Python executable and the backend script
    const pythonPath = process.env.PYTHON_PATH || 'python';
    const backendPath = path.join(__dirname, '../../backend/app/main.py');
    
    // Start the Python process
    pythonProcess = spawn(pythonPath, [backendPath], {
        cwd: path.join(__dirname, '../../backend'),
        env: {
            ...process.env,
            PYTHONPATH: path.join(__dirname, '../../backend')
        }
    });

    pythonProcess.stdout.on('data', (data) => {
        console.log(`Python backend: ${data}`);
    });

    pythonProcess.stderr.on('data', (data) => {
        console.error(`Python backend error: ${data}`);
    });

    pythonProcess.on('close', (code) => {
        console.log(`Python backend process exited with code ${code}`);
    });
}

// Handle app startup
app.whenReady().then(() => {
    // Start the Python backend
    startPythonBackend();
    
    // Create the main window
    createWindow();

    app.on('activate', function () {
        if (BrowserWindow.getAllWindows().length === 0) createWindow();
    });
});

// Handle app closing
app.on('window-all-closed', function () {
    // Kill the Python process when the app closes
    if (pythonProcess) {
        pythonProcess.kill();
    }
    
    if (process.platform !== 'darwin') app.quit();
});

// IPC handlers for communication with the frontend
ipcMain.handle('get-system-telemetry', async () => {
    // This would make an API call to the Python backend
    const response = await fetch('http://127.0.0.1:8000/api/v1/telemetry');
    return response.json();
});

ipcMain.handle('get-available-devices', async () => {
    const response = await fetch('http://127.0.0.1:8000/api/v1/devices');
    return response.json();
});

// Additional IPC handlers can be added here as needed