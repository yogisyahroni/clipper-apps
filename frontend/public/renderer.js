// renderer.js - Frontend JavaScript untuk aplikasi ClipperPro

// Status hardware terakhir
let lastHardwareStatus = null;

// Fungsi untuk memperbarui status hardware
async function updateHardwareStatus() {
    try {
        const telemetry = await window.electronAPI.getSystemTelemetry();
        lastHardwareStatus = telemetry;
        
        // Update tampilan status CPU
        const cpuUsage = telemetry.cpu.total_usage_percent;
        document.getElementById('cpu-status').textContent = `${cpuUsage}%`;
        document.getElementById('cpu-status').className = 'status-value';
        
        // Update tampilan status GPU
        if (telemetry.gpus && telemetry.gpus.length > 0) {
            const gpu = telemetry.gpus[0]; // Gunakan GPU pertama
            document.getElementById('gpu-status').textContent = `${gpu.name} - ${gpu.load_percent}%`;
            document.getElementById('gpu-status').className = 'status-value';
        } else {
            document.getElementById('gpu-status').textContent = 'Not detected';
            document.getElementById('gpu-status').className = 'status-value';
        }
        
        // Update tampilan status RAM
        const ramPercent = telemetry.ram.percent_used;
        document.getElementById('ram-status').textContent = `${ramPercent}%`;
        document.getElementById('ram-status').className = 'status-value';
        
        // Ganti warna teks berdasarkan beban
        updateStatusColor('cpu-status', cpuUsage);
        updateStatusColor('ram-status', ramPercent);
    } catch (error) {
        console.error('Error getting hardware status:', error);
    }
}

// Fungsi untuk mengganti warna status berdasarkan beban
function updateStatusColor(elementId, usage) {
    const element = document.getElementById(elementId);
    if (usage > 80) {
        element.style.color = '#f44336'; // Merah untuk beban tinggi
    } else if (usage > 50) {
        element.style.color = '#ff9800'; // Oranye untuk beban sedang
    } else {
        element.style.color = '#4caf50'; // Hijau untuk beban rendah
    }
}

// Fungsi untuk memuat daftar proyek
async function loadProjects() {
    try {
        const projects = await window.electronAPI.getProjects();
        const projectList = document.getElementById('project-list');
        
        projectList.innerHTML = '';
        
        projects.forEach(project => {
            const li = document.createElement('li');
            li.className = 'project-item';
            li.textContent = project.name;
            li.onclick = () => selectProject(project);
            projectList.appendChild(li);
        });
    } catch (error) {
        console.error('Error loading projects:', error);
    }
}

// Fungsi untuk memilih proyek
function selectProject(project) {
    document.getElementById('current-project-name').textContent = project.name;
    
    // Tandai proyek yang dipilih
    document.querySelectorAll('.project-item').forEach(item => {
        item.classList.remove('active');
    });
    
    // Temukan dan tandai item yang dipilih
    document.querySelectorAll('.project-item').forEach(item => {
        if (item.textContent === project.name) {
            item.classList.add('active');
        }
    });
}

// Fungsi untuk membuat proyek baru
async function createNewProject() {
    const projectName = prompt('Enter project name:');
    if (projectName) {
        try {
            await window.electronAPI.createProject({ name: projectName });
            loadProjects(); // Refresh daftar proyek
        } catch (error) {
            console.error('Error creating project:', error);
        }
    }
}

// Inisialisasi aplikasi
document.addEventListener('DOMContentLoaded', async () => {
    // Update status hardware setiap 2 detik
    await updateHardwareStatus();
    setInterval(updateHardwareStatus, 200);
    
    // Muat daftar proyek
    await loadProjects();
    
    // Tambahkan event listener untuk tombol
    document.getElementById('new-project-btn').addEventListener('click', createNewProject);
    document.getElementById('import-media-btn').addEventListener('click', () => {
        alert('Import media functionality would be implemented here');
    });
    document.getElementById('start-transcription-btn').addEventListener('click', () => {
        alert('Transcription functionality would be implemented here');
    });
    document.getElementById('render-clip-btn').addEventListener('click', () => {
        alert('Rendering functionality would be implemented here');
    });
});

// Tambahkan polling untuk update status hardware
setInterval(async () => {
    try {
        await updateHardwareStatus();
    } catch (error) {
        console.error('Error updating hardware status:', error);
    }
}, 2000);