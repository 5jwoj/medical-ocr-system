const { createApp } = Vue;
const { ElMessage, ElMessageBox, ElDialog, ElUpload } = ElementPlus;

const API_BASE = window.location.origin;

createApp({
    data() {
        return {
            activeTab: 'upload',
            selectedFile: null,
            previewUrl: '',
            uploading: false,
            ocrResult: null,
            records: [],
            statistics: {
                total_records: 0,
                date_range: {},
                diagnosis_distribution: [],
                recent_records: []
            },
            dateFilter: {
                from: '',
                to: ''
            },
            editDialogVisible: false,
            editingRecord: null,
            imageDialogVisible: false,
            viewingImageUrl: '',
            diagnosisChart: null,
            // 主题相关
            currentTheme: 'dark',
            showThemeMenu: false
        };
    },
    methods: {
        // 文件选择
        handleFileSelect(file) {
            this.selectedFile = file.raw;
            this.previewUrl = URL.createObjectURL(file.raw);
        },

        // 清除文件
        clearFile() {
            this.selectedFile = null;
            this.previewUrl = '';
        },

        // 上传文件并识别
        async uploadFile() {
            if (!this.selectedFile) {
                ElMessage.warning('请先选择图片');
                return;
            }

            this.uploading = true;
            const formData = new FormData();
            formData.append('file', this.selectedFile);

            try {
                const response = await fetch(`${API_BASE}/api/upload`, {
                    method: 'POST',
                    body: formData
                });

                const data = await response.json();

                if (data.success) {
                    this.ocrResult = data.record;
                    ElMessage.success('识别成功！请检查并修改识别结果');
                } else {
                    ElMessage.error(data.message || '识别失败');
                }
            } catch (error) {
                console.error('上传失败:', error);
                ElMessage.error('上传失败，请检查网络连接');
            } finally {
                this.uploading = false;
            }
        },

        // 保存识别结果
        async saveResult() {
            if (!this.ocrResult) return;

            try {
                const response = await fetch(`${API_BASE}/api/records/${this.ocrResult.id}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        date: this.ocrResult.date,
                        diagnosis: this.ocrResult.diagnosis,
                        medication: this.ocrResult.medication,
                        notes: this.ocrResult.notes
                    })
                });

                const data = await response.json();
                ElMessage.success('保存成功');
                this.clearResult();
            } catch (error) {
                console.error('保存失败:', error);
                ElMessage.error('保存失败');
            }
        },

        // 清除结果
        clearResult() {
            this.ocrResult = null;
            this.selectedFile = null;
            this.previewUrl = '';
        },

        // 加载记录列表
        async loadRecords() {
            try {
                let url = `${API_BASE}/api/records?skip=0&limit=100`;

                if (this.dateFilter.from) {
                    url += `&date_from=${this.dateFilter.from}`;
                }
                if (this.dateFilter.to) {
                    url += `&date_to=${this.dateFilter.to}`;
                }

                const response = await fetch(url);
                this.records = await response.json();
            } catch (error) {
                console.error('加载记录失败:', error);
                ElMessage.error('加载记录失败');
            }
        },

        // 编辑记录
        editRecord(record) {
            this.editingRecord = { ...record };
            this.editDialogVisible = true;
        },

        // 保存编辑
        async saveEdit() {
            if (!this.editingRecord) return;

            try {
                const response = await fetch(`${API_BASE}/api/records/${this.editingRecord.id}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        date: this.editingRecord.date,
                        diagnosis: this.editingRecord.diagnosis,
                        medication: this.editingRecord.medication,
                        notes: this.editingRecord.notes
                    })
                });

                if (response.ok) {
                    ElMessage.success('保存成功');
                    this.editDialogVisible = false;
                    this.loadRecords();
                } else {
                    ElMessage.error('保存失败');
                }
            } catch (error) {
                console.error('保存失败:', error);
                ElMessage.error('保存失败');
            }
        },

        // 删除记录
        async deleteRecord(id) {
            try {
                await ElMessageBox.confirm('确定要删除这条记录吗？', '提示', {
                    confirmButtonText: '确定',
                    cancelButtonText: '取消',
                    type: 'warning'
                });

                const response = await fetch(`${API_BASE}/api/records/${id}`, {
                    method: 'DELETE'
                });

                if (response.ok) {
                    ElMessage.success('删除成功');
                    this.loadRecords();
                } else {
                    ElMessage.error('删除失败');
                }
            } catch (error) {
                if (error !== 'cancel') {
                    console.error('删除失败:', error);
                    ElMessage.error('删除失败');
                }
            }
        },

        // 查看图片
        viewImage(imagePath) {
            this.viewingImageUrl = `${API_BASE}/api/images/${imagePath}`;
            this.imageDialogVisible = true;
        },

        // 加载统计数据
        async loadStatistics() {
            try {
                const response = await fetch(`${API_BASE}/api/statistics`);
                this.statistics = await response.json();

                // 绘制图表
                this.$nextTick(() => {
                    this.renderDiagnosisChart();
                });
            } catch (error) {
                console.error('加载统计数据失败:', error);
                ElMessage.error('加载统计数据失败');
            }
        },

        // 绘制病证分布图表
        renderDiagnosisChart() {
            if (!this.statistics.diagnosis_distribution || this.statistics.diagnosis_distribution.length === 0) {
                return;
            }

            const ctx = document.getElementById('diagnosisChart');
            if (!ctx) return;

            // 销毁旧图表
            if (this.diagnosisChart) {
                this.diagnosisChart.destroy();
            }

            const labels = this.statistics.diagnosis_distribution.map(item => item.name);
            const data = this.statistics.diagnosis_distribution.map(item => item.count);

            this.diagnosisChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        label: '记录数',
                        data: data,
                        backgroundColor: 'rgba(99, 102, 241, 0.7)',
                        borderColor: 'rgba(99, 102, 241, 1)',
                        borderWidth: 2,
                        borderRadius: 8
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                stepSize: 1
                            }
                        }
                    }
                }
            });
        },

        // 格式化日期
        formatDate(dateStr) {
            const date = new Date(dateStr);
            return date.toLocaleString('zh-CN');
        },

        // 截断文本
        truncate(text, length) {
            if (!text) return '';
            if (text.length <= length) return text;
            return text.substring(0, length) + '...';
        },

        // 切换主题菜单
        toggleThemeMenu() {
            this.showThemeMenu = !this.showThemeMenu;
        },

        // 切换主题
        changeTheme(theme) {
            const themeMap = {
                'dark': '/static/style.css',
                'light': '/static/style-light.css',
                'medical': '/static/style-medical.css',
                'warm': '/static/style-warm.css'
            };

            const link = document.querySelector('link[href*="style"]');
            if (link) {
                link.href = themeMap[theme];
                this.currentTheme = theme;
                this.showThemeMenu = false;

                // 保存用户选择
                localStorage.setItem('theme', theme);

                ElMessage.success(`已切换到${this.getThemeName(theme)}`);
            }
        },

        // 获取主题名称
        getThemeName(theme) {
            const names = {
                'dark': '深色主题',
                'light': '浅色主题',
                'medical': '医疗主题',
                'warm': '温暖主题'
            };
            return names[theme] || '深色主题';
        },

        // 加载保存的主题
        loadSavedTheme() {
            const savedTheme = localStorage.getItem('theme');
            if (savedTheme && savedTheme !== 'dark') {
                this.changeTheme(savedTheme);
            }
        }
    },
    mounted() {
        // 加载保存的主题
        this.loadSavedTheme();

        // 初始加载记录
        this.loadRecords();
    }
}).use(ElementPlus).mount('#app');
