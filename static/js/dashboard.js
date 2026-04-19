// 仪表盘功能管理
class DashboardManager {
    constructor() {
        this.init();
    }

    init() {
        this.loadDashboardData();
        this.setLoginTime();
    }

    // 设置登录时间
    setLoginTime() {
        $('#loginTime').text(new Date().toLocaleString('zh-CN'));
    }

    // 加载仪表盘数据
    async loadDashboardData() {
        try {
            await Promise.all([
                this.loadStatistics(),
                this.loadRecentPosts(),
                this.loadTodayLessons(),
                this.loadSchoolInfo()
            ]);
        } catch (error) {
            console.error('加载仪表盘数据失败:', error);
            utils.showMessage('加载数据失败', 'danger');
        }
    }

    // 加载统计数据
    async loadStatistics() {
        try {
            const response = await utils.apiRequest('/api/web/dashboard/stats/');
            if (response.code === 200) {
                const data = response.data;
                $('#totalUsers').text(data.total_users || 0);
                $('#totalClasses').text(data.total_classes || 0);
                $('#todayPosts').text(data.today_posts || 0);
                $('#activeLessons').text(data.active_lessons || 0);
            }
        } catch (error) {
            // 如果API不可用，使用模拟数据
            this.loadMockStatistics();
        }
    }
    
    // 模拟统计数据
    loadMockStatistics() {
        $('#totalUsers').text('156');
        $('#totalClasses').text('12');
        $('#todayPosts').text('8');
        $('#activeLessons').text('24');
    }

    // 加载最新动态
    async loadRecentPosts() {
        try {
            const response = await utils.apiRequest('/api/web/post/recent/');
            if (response.code === 200) {
                this.displayRecentPosts(response.data);
            } else {
                this.displayMockPosts();
            }
        } catch (error) {
            this.displayMockPosts();
        }
    }

    // 显示最新动态
    displayRecentPosts(posts) {
        const container = $('#recentPosts');
        
        if (!posts || posts.length === 0) {
            container.html(`
                <div class="text-center py-4 text-muted">
                    <i class="fas fa-newspaper fa-2x mb-2"></i>
                    <p>暂无动态</p >
                </div>
            `);
            return;
        }

        let html = '';
        posts.forEach(post => {
            html += `
                <div class="post-item mb-3 p-3 border rounded">
                    <div class="d-flex align-items-center mb-2">
                        < img src="${post.author_avatar || '/static/images/default-avatar.jpg'}" 
                             class="rounded-circle me-2" width="32" height="32">
                        <div>
                            <strong>${post.author_name}</strong>
                            <small class="text-muted ms-2">${this.formatTimeAgo(post.created_at)}</small>
                        </div>
                    </div>
                    <p class="mb-2">${post.content}</p >
                    ${post.topics && post.topics.length > 0 ? `
                        <div class="d-flex">
                            ${post.topics.map(topic => 
                                `<span class="badge bg-light text-dark me-1">#${topic}</span>`
                            ).join('')}
                        </div>
                    ` : ''}
                </div>
            `;
        });
        
        container.html(html);
    }

    // 显示模拟动态数据
    displayMockPosts() {
        const mockPosts = [
            {
                author_name: '李老师',
                author_avatar: '/static/images/default-avatar.jpg',
                created_at: new Date(Date.now() - 10 * 60 * 1000).toISOString(),
                content: '今天小朋友们参加了有趣的户外活动 #户外活动 #游戏时光',
                topics: ['户外活动', '游戏时光']
            },
            {
                author_name: '张园长',
                author_avatar: '/static/images/default-avatar.jpg',
                created_at: new Date(Date.now() - 60 * 60 * 1000).toISOString(),
                content: '本周教学计划已发布，请各位老师查看 #教学计划 #本周安排',
                topics: ['教学计划', '本周安排']
            }
        ];
        
        this.displayRecentPosts(mockPosts);
    }

    // 加载今日课程
    async loadTodayLessons() {
        try {
            const response = await utils.apiRequest('/api/web/lesson/today/');
            if (response.code === 200) {
                this.displayTodayLessons(response.data);
            } else {
                this.displayMockLessons();
            }
        } catch (error) {
            this.displayMockLessons();
        }
    }

    // 显示今日课程
    displayTodayLessons(lessons) {
        const container = $('#todayLessons');
        
        if (!lessons || lessons.length === 0) {
            container.html(`
                <div class="text-center py-3 text-muted">
                    <i class="fas fa-book fa-2x mb-2"></i>
                    <p>今日无课程安排</p >
                </div>
            `);
            return;
        }

        let html = '';
        lessons.forEach(lesson => {
            const badgeClass = this.getCourseTypeBadgeClass(lesson.course_type);
            html += `
                <div class="lesson-item mb-2 p-2 bg-light rounded">
                    <div class="d-flex justify-content-between align-items-center">
                        <strong>${lesson.start_time}</strong>
                        <span class="badge ${badgeClass}">${lesson.course_type_display}</span>
                    </div>
                    <small>${lesson.course_name} - ${lesson.class_name}</small>
                </div>
            `;
        });
        
        container.html(html);
    }

    // 显示模拟课程数据
    displayMockLessons() {
        const mockLessons = [
            {
                start_time: '09:00',
                course_type: 'math',
                course_type_display: '数学',
                course_name: '数数游戏',
                class_name: '小一班'
            },
            {
                start_time: '10:30',
                course_type: 'art',
                course_type_display: '艺术',
                course_name: '绘画创作',
                class_name: '中二班'
            },
            {
                start_time: '14:00',
                course_type: 'sports',
                course_type_display: '体育',
                course_name: '户外活动',
                class_name: '全体班级'
            }
        ];
        
        this.displayTodayLessons(mockLessons);
    }

    // 加载学校信息
    async loadSchoolInfo() {
        try {
            const response = await utils.apiRequest('/api/web/school/info/');
            if (response.code === 200) {
                $('#schoolName').text(response.data.school_name || '智慧幼儿园示范园');
            }
        } catch (error) {
            $('#schoolName').text('智慧幼儿园示范园');
        }
    }

    // 获取课程类型对应的徽章类
    getCourseTypeBadgeClass(courseType) {
        const classMap = {
            'language': 'bg-primary',
            'math': 'bg-success',
            'science': 'bg-info',
            'art': 'bg-warning',
            'music': 'bg-purple',
            'sports': 'bg-danger',
            'life': 'bg-secondary',
            'other': 'bg-dark'
        };
        return classMap[courseType] || 'bg-secondary';
    }

    // 格式化时间显示（几分钟前/几小时前）
    formatTimeAgo(timestamp) {
        const now = new Date();
        const time = new Date(timestamp);
        const diffInSeconds = Math.floor((now - time) / 1000);
        
        if (diffInSeconds < 60) {
            return '刚刚';
        } else if (diffInSeconds < 3600) {
            return Math.floor(diffInSeconds / 60) + '分钟前';
        } else if (diffInSeconds < 86400) {
            return Math.floor(diffInSeconds / 3600) + '小时前';
        } else {
            return utils.formatDate(time, 'MM-DD HH:mm');
        }
    }
}

// 页面加载完成后初始化
$(document).ready(function() {
    if ($('#dashboard').length) {
        new DashboardManager();
    }
});