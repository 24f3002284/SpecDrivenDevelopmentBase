document.addEventListener('DOMContentLoaded', () => {
    // ----------------------------------------------------
    // Theme Management (Light / Dark Mode)
    // ----------------------------------------------------
    const themeToggleBtn = document.querySelector('.theme-toggle-btn');
    
    // Function to set theme
    const setTheme = (theme) => {
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);
    };

    // Initialize theme
    const savedTheme = localStorage.getItem('theme');
    const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    
    if (savedTheme) {
        setTheme(savedTheme);
    } else if (systemPrefersDark) {
        setTheme('dark');
    } else {
        setTheme('light');
    }

    // Toggle theme on button click
    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            const currentTheme = document.documentElement.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            setTheme(newTheme);
        });
    }

    // ----------------------------------------------------
    // Alert Notification Disappear
    // ----------------------------------------------------
    const alertCloses = document.querySelectorAll('.alert-close');
    alertCloses.forEach(btn => {
        btn.addEventListener('click', (e) => {
            const alert = e.target.closest('.alert');
            if (alert) {
                alert.style.opacity = '0';
                setTimeout(() => alert.remove(), 300);
            }
        });
    });

    // Auto-dismiss success alerts after 4 seconds
    const successAlerts = document.querySelectorAll('.alert-success');
    successAlerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        }, 4000);
    });

    // ----------------------------------------------------
    // HTML5 Drag and Drop API
    // ----------------------------------------------------
    const taskCards = document.querySelectorAll('.task-card');
    const taskLists = document.querySelectorAll('.task-list');

    taskCards.forEach(card => {
        card.addEventListener('dragstart', (e) => {
            card.classList.add('dragging');
            e.dataTransfer.setData('text/plain', card.dataset.id);
            // Visual effect for drag image
            e.dataTransfer.effectAllowed = 'move';
        });

        card.addEventListener('dragend', () => {
            card.classList.remove('dragging');
        });
    });

    taskLists.forEach(list => {
        const column = list.closest('.kanban-column');
        
        list.addEventListener('dragover', (e) => {
            e.preventDefault(); // Required to allow drop
            e.dataTransfer.dropEffect = 'move';
        });

        list.addEventListener('dragenter', (e) => {
            e.preventDefault();
            column.classList.add('drag-over');
        });

        list.addEventListener('dragleave', () => {
            column.classList.remove('drag-over');
        });

        list.addEventListener('drop', async (e) => {
            e.preventDefault();
            column.classList.remove('drag-over');
            
            const taskId = e.dataTransfer.getData('text/plain');
            const draggedCard = document.querySelector(`.task-card[data-id="${taskId}"]`);
            
            if (!draggedCard) return;

            const newStatus = column.dataset.status;
            const oldStatus = draggedCard.closest('.kanban-column').dataset.status;

            // If dropped in the same column, do nothing
            if (newStatus === oldStatus) return;

            // Call API to update status in SQLite
            try {
                const response = await fetch(`/tasks/${taskId}/update-status`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ status: newStatus })
                });

                const result = await response.json();

                if (result.success) {
                    // Update DOM: Move task card to new list
                    list.appendChild(draggedCard);
                    
                    // Update Column Task Counters
                    updateTaskCounters();
                    
                    // If moved to "done", show visually, otherwise ensure regular appearance
                    updateCardAppearance(draggedCard, newStatus);
                } else {
                    console.error('Failed to update task status:', result.message);
                    showToast('Failed to move task: ' + result.message, 'error');
                }
            } catch (err) {
                console.error('Error updating task status:', err);
                showToast('Network error while moving task', 'error');
            }
        });
    });

    // Helper to recount cards in columns
    function updateTaskCounters() {
        document.querySelectorAll('.kanban-column').forEach(column => {
            const count = column.querySelectorAll('.task-card').length;
            const counterBadge = column.querySelector('.task-count');
            if (counterBadge) {
                counterBadge.textContent = count;
            }
        });
    }

    // Helper to dynamically tweak visual properties based on column drop
    function updateCardAppearance(card, status) {
        const completeBtn = card.querySelector('.btn-complete');
        if (status === 'done') {
            if (completeBtn) completeBtn.style.display = 'none';
        } else {
            if (completeBtn) completeBtn.style.display = 'inline-flex';
        }
    }

    // ----------------------------------------------------
    // Modal Event Handlers
    // ----------------------------------------------------
    const modalTriggers = document.querySelectorAll('[data-toggle="modal"]');
    const modals = document.querySelectorAll('.modal');
    const modalCloses = document.querySelectorAll('.modal-close, [data-dismiss="modal"]');

    // Function to open modal
    const openModal = (modalId) => {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.add('show');
            document.body.style.overflow = 'hidden'; // Lock background scrolling
        }
    };

    // Function to close modal
    const closeModal = (modal) => {
        modal.classList.remove('show');
        document.body.style.overflow = ''; // Unlock scrolling
    };

    // Add trigger listeners
    modalTriggers.forEach(trigger => {
        trigger.addEventListener('click', (e) => {
            e.preventDefault();
            const targetId = trigger.getAttribute('data-target');
            
            // If it is the edit modal, pre-fill data attributes
            if (trigger.classList.contains('btn-edit')) {
                const taskId = trigger.dataset.id;
                const title = trigger.dataset.title;
                const description = trigger.dataset.description;
                const status = trigger.dataset.status;
                const priority = trigger.dataset.priority;
                const dueDate = trigger.dataset.dueDate;
                
                const editModal = document.getElementById(targetId);
                if (editModal) {
                    // Set Form Action Route URL dynamically
                    const form = editModal.querySelector('form');
                    form.action = `/tasks/${taskId}/edit`;
                    
                    // Fill input fields
                    editModal.querySelector('#edit-title').value = title || '';
                    editModal.querySelector('#edit-description').value = description || '';
                    editModal.querySelector('#edit-status').value = status || 'todo';
                    editModal.querySelector('#edit-priority').value = priority || 'medium';
                    editModal.querySelector('#edit-due-date').value = dueDate || '';
                }
            }
            
            openModal(targetId);
        });
    });

    // Add close listeners
    modalCloses.forEach(closeBtn => {
        closeBtn.addEventListener('click', (e) => {
            const modal = e.target.closest('.modal');
            if (modal) closeModal(modal);
        });
    });

    // Close modals on clicking overlay backdrop
    modals.forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                closeModal(modal);
            }
        });
    });

    // ----------------------------------------------------
    // Toast Notification Creator (Dynamic fallback)
    // ----------------------------------------------------
    function showToast(message, type = 'success') {
        const alertsContainer = document.querySelector('.alerts-container') || createAlertsContainer();
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type}`;
        
        alertDiv.innerHTML = `
            <span>${message}</span>
            <button type="button" class="alert-close">&times;</button>
        `;
        
        alertsContainer.appendChild(alertDiv);
        
        // Listen to close click
        alertDiv.querySelector('.alert-close').addEventListener('click', () => {
            alertDiv.style.opacity = '0';
            setTimeout(() => alertDiv.remove(), 300);
        });
        
        // Dismiss after 4s
        setTimeout(() => {
            alertDiv.style.opacity = '0';
            setTimeout(() => alertDiv.remove(), 300);
        }, 4000);
    }
    
    function createAlertsContainer() {
        const container = document.createElement('div');
        container.className = 'alerts-container';
        const main = document.querySelector('main');
        if (main) {
            main.insertBefore(container, main.firstChild);
        } else {
            document.body.insertBefore(container, document.body.firstChild);
        }
        return container;
    }
});
