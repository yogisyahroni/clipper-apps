import React, { useState, useEffect } from 'react';
import './styles.css';

// Komponen utama aplikasi
function App() {
  const [projects, setProjects] = useState([]);
  const [selectedProject, setSelectedProject] = useState(null);
  const [hardwareStatus, setHardwareStatus] = useState({
    cpu: { total_usage_percent: 0 },
    gpus: [],
    ram: { percent_used: 0 }
  });
  const [activeTab, setActiveTab] = useState('dashboard');

  // Fungsi untuk memperbarui status hardware
  useEffect(() => {
    const fetchHardwareStatus = async () => {
      try {
        if (window.electronAPI) {
          const status = await window.electronAPI.getSystemTelemetry();
          setHardwareStatus(status);
        }
      } catch (error) {
        console.error('Error fetching hardware status:', error);
      }
    };

    // Ambil status awal
    fetchHardwareStatus();

    // Perbarui status setiap 2 detik
    const interval = setInterval(fetchHardwareStatus, 2000);

    return () => clearInterval(interval);
  }, []);

  // Fungsi untuk memuat proyek
  useEffect(() => {
    const fetchProjects = async () => {
      try {
        if (window.electronAPI) {
          const projectList = await window.electronAPI.getProjects();
          setProjects(projectList);
        }
      } catch (error) {
        console.error('Error fetching projects:', error);
      }
    };

    fetchProjects();
  }, []);

  // Fungsi untuk membuat proyek baru
  const createNewProject = async () => {
    const projectName = prompt('Enter project name:');
    if (projectName) {
      try {
        if (window.electronAPI) {
          await window.electronAPI.createProject({ name: projectName });
          // Refresh daftar proyek
          const projectList = await window.electronAPI.getProjects();
          setProjects(projectList);
        }
      } catch (error) {
        console.error('Error creating project:', error);
      }
    }
  };

  // Fungsi untuk memilih proyek
  const selectProject = (project) => {
    setSelectedProject(project);
    setActiveTab('project');
  };

  // Fungsi untuk menghapus proyek
  const deleteProject = async (projectId) => {
    try {
      if (window.electronAPI) {
        await window.electronAPI.deleteProject(projectId);
        // Refresh daftar proyek
        const projectList = await window.electronAPI.getProjects();
        setProjects(projectList);
        
        if (selectedProject && selectedProject.id === projectId) {
          setSelectedProject(null);
        }
      }
    } catch (error) {
      console.error('Error deleting project:', error);
    }
 };

  return (
    <div className="app-container">
      <div className="sidebar">
        <h2>ClipperPro</h2>
        <button className="btn" onClick={createNewProject}>New Project</button>
        <h3>Projects</h3>
        <ul className="project-list">
          {projects.map(project => (
            <li 
              key={project.id} 
              className={`project-item ${selectedProject && selectedProject.id === project.id ? 'active' : ''}`}
              onClick={() => selectProject(project)}
            >
              {project.name}
              <button 
                className="delete-btn" 
                onClick={(e) => {
                  e.stopPropagation();
                  deleteProject(project.id);
                }}
              >
                ×
              </button>
            </li>
          ))}
        </ul>
      </div>
      
      <div className="main-content">
        <div className="header">
          <h1>{selectedProject ? selectedProject.name : 'Dashboard'}</h1>
          <div className="tabs">
            <button 
              className={activeTab === 'dashboard' ? 'tab active' : 'tab'} 
              onClick={() => setActiveTab('dashboard')}
            >
              Dashboard
            </button>
            <button 
              className={activeTab === 'project' ? 'tab active' : 'tab'} 
              onClick={() => setActiveTab('project')}
              disabled={!selectedProject}
            >
              Project
            </button>
            <button 
              className={activeTab === 'settings' ? 'tab active' : 'tab'} 
              onClick={() => setActiveTab('settings')}
            >
              Settings
            </button>
          </div>
        </div>
        
        <div className="content">
          {activeTab === 'dashboard' && (
            <DashboardView hardwareStatus={hardwareStatus} />
          )}
          
          {activeTab === 'project' && selectedProject && (
            <ProjectView project={selectedProject} />
          )}
          
          {activeTab === 'settings' && (
            <SettingsView />
          )}
        </div>
      </div>
    </div>
 );
}

// Komponen Dashboard
function DashboardView({ hardwareStatus }) {
  return (
    <div>
      <div className="hardware-status">
        <h3>System Status</h3>
        <div className="status-item">
          <span className="status-label">CPU Usage:</span>
          <span className={`status-value ${getStatusColor(hardwareStatus.cpu.total_usage_percent)}`}>
            {hardwareStatus.cpu.total_usage_percent}%
          </span>
        </div>
        <div className="status-item">
          <span className="status-label">RAM Usage:</span>
          <span className={`status-value ${getStatusColor(hardwareStatus.ram.percent_used)}`}>
            {hardwareStatus.ram.percent_used}%
          </span>
        </div>
        {hardwareStatus.gpus.length > 0 && (
          <div className="status-item">
            <span className="status-label">GPU Usage:</span>
            <span className={`status-value ${getStatusColor(hardwareStatus.gpus[0].load_percent)}`}>
              {hardwareStatus.gpus[0].name} - {hardwareStatus.gpus[0].load_percent}%
            </span>
          </div>
        )}
      </div>
      
      <div className="quick-actions">
        <h3>Quick Actions</h3>
        <button className="btn">Import Media</button>
        <button className="btn btn-secondary">Transcribe</button>
        <button className="btn btn-secondary">Render Clip</button>
      </div>
    </div>
  );
}

// Komponen Tampilan Proyek
function ProjectView({ project }) {
  return (
    <div>
      <h2>Project: {project.name}</h2>
      <p>Status: {project.status}</p>
      <div className="project-actions">
        <button className="btn">Import Media</button>
        <button className="btn btn-secondary">Process Media</button>
        <button className="btn btn-secondary">Create Clips</button>
        <button className="btn btn-secondary">Render Project</button>
      </div>
    </div>
  );
}

// Komponen Pengaturan
function SettingsView() {
  return (
    <div>
      <h2>Settings</h2>
      <div className="settings-section">
        <h3>Hardware Configuration</h3>
        <p>Configure your hardware settings for optimal performance</p>
      </div>
      <div className="settings-section">
        <h3>Rendering Presets</h3>
        <p>Manage your rendering presets for different platforms</p>
      </div>
    </div>
  );
}

// Fungsi untuk menentukan warna status
function getStatusColor(usage) {
  if (usage > 80) return 'status-high';
  if (usage > 50) return 'status-medium';
  return 'status-low';
}

export default App;