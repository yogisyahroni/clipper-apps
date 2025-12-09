const { contextBridge, ipcRenderer } = require('electron');

// Expose protected methods that allow the renderer process to use
// the ipcRenderer without exposing the entire object
contextBridge.exposeInMainWorld('electronAPI', {
    // Hardware telemetry
    getSystemTelemetry: () => ipcRenderer.invoke('get-system-telemetry'),
    getAvailableDevices: () => ipcRenderer.invoke('get-available-devices'),
    
    // Media operations
    onTelemetryUpdate: (callback) => ipcRenderer.on('telemetry-update', (event, data) => callback(data)),
    removeTelemetryListener: () => ipcRenderer.removeAllListeners('telemetry-update'),
    
    // Project operations
    createProject: (projectData) => ipcRenderer.invoke('create-project', projectData),
    getProjects: () => ipcRenderer.invoke('get-projects'),
    deleteProject: (projectId) => ipcRenderer.invoke('delete-project', projectId),
    
    // Media operations
    uploadMedia: async (filePath) => {
        // This would handle file upload to the backend
        return ipcRenderer.invoke('upload-media', filePath);
    },
    
    // AI operations
    startTranscription: (mediaId, options) => ipcRenderer.invoke('start-transcription', mediaId, options),
    getTranscription: (transcriptId) => ipcRenderer.invoke('get-transcription', transcriptId),
    
    // Rendering operations
    queueRendering: (clipId, preset) => ipcRenderer.invoke('queue-rendering', clipId, preset),
    getRenderingProgress: (taskId) => ipcRenderer.invoke('get-rendering-progress', taskId),
    
    // Other operations would be added here as needed
});

// Additional API functions can be added as the application grows