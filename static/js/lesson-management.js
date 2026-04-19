// 教学管理功能
class LessonManagement {
    constructor() {
        this.currentWeekStart = utils.getCurrentWeekMonday();
        this.timeSlots = this.generateTimeSlots();
        this.lessonPlans = {};
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadTeachingSummary();
        this.loadLessonPlan();
        this.initializeTimeTable();
    }

    bindEvents() {
        // 周导航
        $('#prevWeek').click(() => this.navigateWeek(-1));
        $('#currentWeek').click(() => this.navigateWeek(0));
        $('#nextWeek').click(() => this.navigateWeek(1));
        
        // 发布教学计划表单
        $('#publishLessonForm').submit((e) => this.handlePublishLesson(e));
        
        // 添加课程项
        $('#addLessonItem').click(() => this.addLessonItem());
        
        // 课程操作
        $(document).on('click', '.mark-complete-btn', (e) => this.handleMarkComplete(e));
        $(document).on('click', '.edit-lesson-btn', (e) => this.handleEditLesson(e));
        $(document).on('click', '.delete-lesson-btn', (e) => this.handleDeleteLesson(e));
        
        // 模板管理
        $('#applyTemplate').click(() => this.applyTemplate());
    }

    // 生成时间槽位
    generateTimeSlots() {
        const slots = [];
        for (let hour = 8; hour <= 17; hour++) {
            for (let minute = 0; minute < 60; minute += 30) {
                slots.push(`${hour.toString().padStart(2, '0')}:${minute.toString().padStart(2, '0')}`);
            }
        }
        return slots;
    }

    // 初始化时间表
    initializeTimeTable() {
        const tbody = $('#lessonPlanTable tbody');
        tbody.empty();
        
        this.timeSlots.forEach(time => {
            const row = $('<tr></tr>');
            row.append(`<td class="fw-bold align-middle">${time}</td>`);
            
            // 添加每天的单元格
            for (let i = 0; i < 7; i++) {
                row.append('<td class="lesson-cell"></td>');
            }
            
            tbody.append(row);
        });
    }

    // 加载教学汇总数据
    async loadTeachingSummary() {
        try {
            const response = await utils.apiRequest(
                `/api/web/lesson/teaching-summary/?week_start_date=${utils.formatDate(this.currentWeekStart)}`
            );
            
            if (response.code === 200) {
                this.displayTeachingSummary(response.data);
            } else {
                this.displayMockSummary();
            }
        } catch (error) {
            this.displayMockSummary();
        }
    }

    // 显示教学汇总
    displayTeachingSummary(data) {
        $('#totalLessons').text(data.total_lessons || 0);
        $('#completedLessons').text(data.completed_lessons || 0);
        $('#teachingHours').text((data.total_teaching_hours || 0) + 'h');
        $('#attendanceRate').text((data.attendance_rate || 0) + '%');
    }

    // 显示模拟汇总数据
    displayMockSummary() {
        $('#totalLessons').text('24');
        $('#completedLessons').text('18');
        $('#teachingHours').text('12h');
        $('#attendanceRate').text('95%');
    }

    // 加载教学计划
    async loadLessonPlan() {
        this.updateWeekDisplay();
        
        try {
            const response = await utils.apiRequest(
                `/api/web/lesson/week/?week_start_date=${utils.formatDate(this.currentWeekStart)}`
            );
            
            if (response.code === 200) {
                this.lessonPlans = response.data.plan_info || {};
                this.displayLessonPlanTable();
                
                if (response.data.image_info) {
                    this.displayLessonPlanImage(response.data.image_info);
                } else {
                    this.displayEmptyImage();
                }
            } else {
                this.displayEmptyPlan();
            }
        } catch (error) {
            this.displayEmptyPlan();
        }
    }

    // 显示教学计划表格
    displayLessonPlanTable() {
        // 清空所有课程单元格
        $('.lesson-cell').empty();
        
        const weekdays = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];
        
        weekdays.forEach((weekday, dayIndex) => {
            const lessons = this.lessonPlans[weekday] || [];
            
            lessons.forEach(lesson => {
                const timeSlot = lesson.start_time ? lesson.start_time.substring(0, 5) : '';
                const rowIndex = this.timeSlots.indexOf(timeSlot);
                
                if (rowIndex !== -1) {
                    const cell = $(`#lessonPlanTable tbody tr:eq(${rowIndex}) td:eq(${dayIndex + 1})`);
                    cell.append(this.createLessonCard(lesson));
                }
            });
        });
    }

    // 创建课程卡片
    createLessonCard(lesson) {
        const completedClass = lesson.is_completed ? 'completed' : '';
        const completedBadge = lesson.is_completed ? 
            '<span class="badge bg-success">已完成</span>' : 
            '<span class="badge bg-secondary">未完成</span>';
        
        return `
            <div class="lesson-card p-2 mb-2 border rounded ${completedClass}" data-lesson-id="${lesson.id}">
                <div class="d-flex justify-content-between align-items-start">
                    <div>
                        <strong class="d-block">${lesson.course_name}</strong>
                        <small class="text-muted">${lesson.teacher_name}</small>
                    </div>
                    ${completedBadge}
                </div>
                <div class="mt-1">
                    <small class="text-muted">${lesson.course_type_display}</small>
                    ${lesson.description ? `<br><small>${lesson.description}</small>` : ''}
                </div>
                <div class="mt-2 text-end">
                    <button class="btn btn-sm btn-outline-primary mark-complete-btn" 
                            ${lesson.is_completed ? 'disabled' : ''}>
                        <i class="fas fa-check"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-info edit-lesson-btn">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-danger delete-lesson-btn">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        `;
    }

    // 显示教学计划图片
    displayLessonPlanImage(imageInfo) {
        $('#lessonPlanImageContainer').html(`
            < img src="${imageInfo.image_url}" alt="教学计划图片" class="img-fluid shadow" 
                 style="max-height: 600px;">
            <div class="mt-2">
                <small class="text-muted">
                    发布时间: ${utils.formatDate(imageInfo.published_at, 'MM-DD HH:mm')}
                </small>
            </div>
        `);
        $('#downloadImageBtn').show();
    }

    // 显示空计划状态
    displayEmptyPlan() {
        this.initializeTimeTable();
        this.displayEmptyImage();
    }

    // 显示空图片状态
    displayEmptyImage() {
        $('#lessonPlanImageContainer').html(`
            <div class="text-muted py-5">
                <i class="fas fa-book fa-3x mb-3"></i>
                <p>暂无教学计划图片</p >
            </div>
        `);
        $('#downloadImageBtn').hide();
    }

    // 周导航
    navigateWeek(direction) {
        if (direction === 0) {
            this.currentWeekStart = utils.getCurrentWeekMonday();
        } else {
            this.currentWeekStart.setDate(this.currentWeekStart.getDate() + (direction * 7));
        }
        
        this.loadTeachingSummary();
        this.loadLessonPlan();
    }

    // 更新周显示
    updateWeekDisplay() {
        const weekEnd = new Date(this.currentWeekStart);
        weekEnd.setDate(weekEnd.getDate() + 6);
        
        const startStr = utils.formatDate(this.currentWeekStart, 'MM月DD日');
        const endStr = utils.formatDate(weekEnd, 'MM月DD日');
        
        $('#weekDisplay').text(`${startStr} - ${endStr}`);
    }

    // 添加课程项
    addLessonItem() {
        const newItem = `
            <div class="lesson-item card mb-3">
                <div class="card-body">
                    <div class="row">
                        <div class="col-md-3">
                            <label class="form-label">星期</label>
                            <select class="form-select weekday-select" required>
                                <option value="">选择星期</option>
                                <option value="monday">周一</option>
                                <option value="tuesday">周二</option>
                                <option value="wednesday">周三</option>
                                <option value="thursday">周四</option>
                                <option value="friday">周五</option>
                                <option value="saturday">周六</option>
                                <option value="sunday">周日</option>
                            </select>
                        </div>
                        <div class="col-md-3">
                            <label class="form-label">时间</label>
                            <input type="time" class="form-control time-input" required>
                        </div>
                        <div class="col-md-3">
                            <label class="form-label">课时（分钟）</label>
                            <input type="number" class="form-control duration-input" value="45" min="5" max="480" required>
                        </div>
                        <div class="col-md-3">
                            <label class="form-label">课程类型</label>
                            <select class="form-select course-type-select" required>
                                <option value="">选择类型</option>
                                <option value="language">语言</option>
                                <option value="math">数学</option>
                                <option value="science">科学</option>
                                <option value="art">艺术</option>
                                <option value="music">音乐</option>
                                <option value="sports">体育</option>
                                <option value="life">生活</option>
                                <option value="other">其他</option>
                            </select>
                        </div>
                    </div>
                    <div class="row mt-2">
                        <div class="col-md-6">
                            <label class="form-label">课程名称</label>
                            <input type="text" class="form-control course-name-input" placeholder="请输入课程名称" required>
                        </div>
                        <div class="col-md-6">
                            <label class="form-label">教学目标</label>
                            <input type="text" class="form-control objectives-input" placeholder="请输入教学目标">
                        </div>
                    </div>
                    <div class="row mt-2">
                        <div class="col-12">
                            <label class="form-label">课程描述</label>
                            <textarea class="form-control description-input" rows="2" placeholder="请输入课程描述"></textarea>
                        </div>
                    </div>
                    <div class="row mt-2">
                        <div class="col-12">
                            <label class="form-label">教学材料</label>
                            <textarea class="form-control materials-input" rows="2" placeholder="请输入所需教学材料"></textarea>
                        </div>
                    </div>
                    <div class="text-end mt-2">
                        <button type="button" class="btn btn-sm btn-danger remove-lesson-btn">
                            <i class="fas fa-trash"></i> 删除
                        </button>
                    </div>
                </div>
            </div>
        `;
        
        $('#lessonItemsContainer').append(newItem);
    }

    // 处理发布教学计划
    async handlePublishLesson(e) {
        e.preventDefault();
        
        const weekStartDate = $('#weekStartDate').val();
        const grade = $('#gradeSelect').val();
        
        if (!weekStartDate || !grade) {
            utils.showMessage('请选择周开始日期和适用年级', 'warning');
            return;
        }
        
        const lessonData = this.collectLessonData();
        if (lessonData.length === 0) {
            utils.showMessage('请至少添加一个课程', 'warning');
            return;
        }

        const submitBtn = $('#publishLessonForm button[type="submit"]');
        utils.setLoading(submitBtn, true, '发布中...');

        try {
            const response = await utils.apiRequest('/api/web/lesson/publish/', {
                method: 'POST',
                body: JSON.stringify({
                    week_start_date: weekStartDate,
                    lesson_data: lessonData,
                    grade: grade
                })
            });

            if (response.code === 200) {
                utils.showMessage('教学计划发布成功', 'success');
                $('#publishLessonModal').modal('hide');
                this.loadLessonPlan();
                this.loadTeachingSummary();
            } else {
                utils.showMessage(response.error_msg || '发布失败', 'danger');
            }
        } catch (error) {
            utils.showMessage('网络错误，请重试', 'danger');
        } finally {
            utils.setLoading(submitBtn, false);
        }
    }

    // 收集课程数据
    collectLessonData() {
        const lessonData = [];
        
        $('#lessonItemsContainer .lesson-item').each(function() {
            const item = {
                course: $(this).find('.course-name-input').val(),
                time: $(this).find('.time-input').val(),
                week_day: $(this).find('.weekday-select').val(),
                course_type: $(this).find('.course-type-select').val(),
                description: $(this).find('.description-input').val(),
                objectives: $(this).find('.objectives-input').val(),
                materials: $(this).find('.materials-input').val(),
                duration_minutes: parseInt($(this).find('.duration-input').val())
            };
            
            if (item.course && item.time && item.week_day) {
                lessonData.push(item);
            }
        });
        
        return lessonData;
    }

    // 处理标记完成
    async handleMarkComplete(e) {
        const lessonId = $(e.currentTarget).closest('.lesson-card').data('lesson-id');
        
        utils.confirmDialog('确定标记该课程为已完成吗？', async () => {
            try {
                const response = await utils.apiRequest('/api/web/lesson/mark-completed/', {
                    method: 'POST',
                    body: JSON.stringify({
                        lesson_id: lessonId,
                        completion_notes: '课程已完成'
                    })
                });

                if (response.code === 200) {
                    utils.showMessage('标记成功', 'success');
                    this.loadLessonPlan();
                    this.loadTeachingSummary();
                } else {
                    utils.showMessage(response.error_msg || '标记失败', 'danger');
                }
            } catch (error) {
                utils.showMessage('网络错误，请重试', 'danger');
            }
        });
    }

    // 处理编辑课程
    handleEditLesson(e) {
        const lessonId = $(e.currentTarget).closest('.lesson-card').data('lesson-id');
        utils.showMessage('编辑功能开发中...', 'info');
    }

    // 处理删除课程
    async handleDeleteLesson(e) {
        const lessonId = $(e.currentTarget).closest('.lesson-card').data('lesson-id');
        
        utils.confirmDialog('确定删除该课程吗？', async () => {
            try {
                // 实现删除逻辑
                utils.showMessage('删除功能开发中...', 'info');
            } catch (error) {
                utils.showMessage('网络错误，请重试', 'danger');
            }
        });
    }

    // 应用模板
    applyTemplate() {
        utils.showMessage('模板功能开发中...', 'info');
    }
}

// 下载图片功能
$('#downloadImageBtn').click(function() {
    const imageUrl = $('#lessonPlanImageContainer img').attr('src');
    if (imageUrl) {
        window.open(imageUrl, '_blank');
    }
});

// 删除课程项
$(document).on('click', '.remove-lesson-btn', function() {
    if ($('#lessonItemsContainer .lesson-item').length > 1) {
        $(this).closest('.lesson-item').remove();
    } else {
        utils.showMessage('至少需要保留一个课程项', 'warning');
    }
});

// 页面加载完成后初始化
$(document).ready(function() {
    if ($('#lessonPlanTable').length) {
        new LessonManagement();
    }
});
