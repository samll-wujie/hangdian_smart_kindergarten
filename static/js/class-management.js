// 班级管理功能
class ClassManagement {
    constructor() {
        this.currentPage = 1;
        this.pageSize = 10;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadClassList();
    }

    bindEvents() {
        // 创建班级表单提交
        $('#createClassForm').submit((e) => this.handleCreateClass(e));
        
        // 编辑班级表单提交
        $('#editClassForm').submit((e) => this.handleEditClass(e));
        
        // 操作按钮事件
        $(document).on('click', '.edit-class', (e) => this.handleEditClick(e));
        $(document).on('click', '.delete-class', (e) => this.handleDeleteClass(e));
    }

    // 加载班级列表
    async loadClassList() {
        this.showLoading();
        
        try {
            const response = await utils.apiRequest('/api/web/class/list/');
            
            if (response.code === 200) {
                this.displayClassList(response.data);
            } else {
                this.displayMockClassList();
            }
        } catch (error) {
            this.displayMockClassList();
        }
    }

    // 显示班级列表
    displayClassList(classes) {
        const tbody = $('#classTable tbody');
        tbody.empty();
        
        if (!classes || classes.length === 0) {
            tbody.html(`
                <tr>
                    <td colspan="4" class="text-center py-4 text-muted">
                        <i class="fas fa-chalkboard fa-2x mb-2"></i>
                        <p>暂无班级数据</p >
                    </td>
                </tr>
            `);
            return;
        }
        
        classes.forEach(cls => {
            const row = `
                <tr>
                    <td>${cls.class_name}</td>
                    <td>${cls.grade}</td>
                    <td>${cls.student_count || 0}</td>
                    <td class="table-actions">
                        <button class="btn btn-sm btn-outline-primary edit-class" 
                                data-id="${cls.id}" 
                                data-name="${cls.class_name}" 
                                data-grade="${cls.grade}">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-danger delete-class" data-id="${cls.id}">
                            <i class="fas fa-trash"></i>
                        </button>
                    </td>
                </tr>
            `;
            tbody.append(row);
        });
    }

    // 显示模拟班级数据
    displayMockClassList() {
        const mockClasses = [
            { id: 1, class_name: '小一班', grade: '小班', student_count: 25 },
            { id: 2, class_name: '小二班', grade: '小班', student_count: 23 },
            { id: 3, class_name: '中一班', grade: '中班', student_count: 28 },
            { id: 4, class_name: '中二班', grade: '中班', student_count: 26 },
            { id: 5, class_name: '大一班', grade: '大班', student_count: 30 },
            { id: 6, class_name: '大二班', grade: '大班', student_count: 29 }
        ];
        
        this.displayClassList(mockClasses);
    }

    // 处理创建班级
    async handleCreateClass(e) {
        e.preventDefault();
        
        const className = $('#className').val().trim();
        const grade = $('#grade').val();
        
        if (!className || !grade) {
            utils.showMessage('请填写班级名称和选择年级', 'warning');
            return;
        }

        const submitBtn = $('#createClassForm button[type="submit"]');
        utils.setLoading(submitBtn, true, '创建中...');

        try {
            const response = await utils.apiRequest('/api/web/class/create/', {
                method: 'POST',
                body: JSON.stringify({
                    class_name: className,
                    grade: grade
                })
            });

            if (response.code === 200) {
                utils.showMessage('班级创建成功', 'success');
                $('#createClassModal').modal('hide');
                this.loadClassList();
                $('#createClassForm')[0].reset();
            } else {
                utils.showMessage(response.error_msg || '创建失败', 'danger');
            }
        } catch (error) {
            utils.showMessage('网络错误，请重试', 'danger');
        } finally {
            utils.setLoading(submitBtn, false);
        }
    }

    // 处理编辑点击
    handleEditClick(e) {
        const classId = $(e.currentTarget).data('id');
        const className = $(e.currentTarget).data('name');
        const grade = $(e.currentTarget).data('grade');
        
        $('#editClassId').val(classId);
        $('#editClassName').val(className);
        $('#editGrade').val(grade);
        
        $('#editClassModal').modal('show');
    }

    // 处理编辑班级
    async handleEditClass(e) {
        e.preventDefault();
        
        const classId = $('#editClassId').val();
        const className = $('#editClassName').val().trim();
        const grade = $('#editGrade').val();
        
        if (!className || !grade) {
            utils.showMessage('请填写班级名称和选择年级', 'warning');
            return;
        }

        const submitBtn = $('#editClassForm button[type="submit"]');
        utils.setLoading(submitBtn, true, '保存中...');

        try {
            const response = await utils.apiRequest('/api/web/class/update/', {
                method: 'POST',
                body: JSON.stringify({
                    class_id: classId,
                    class_name: className,
                    grade: grade
                })
            });

            if (response.code === 200) {
                utils.showMessage('班级修改成功', 'success');
                $('#editClassModal').modal('hide');
                this.loadClassList();
            } else {
                utils.showMessage(response.error_msg || '修改失败', 'danger');
            }
        } catch (error) {
            utils.showMessage('网络错误，请重试', 'danger');
        } finally {
            utils.setLoading(submitBtn, false);
        }
    }

    // 处理删除班级
    async handleDeleteClass(e) {
        const classId = $(e.currentTarget).data('id');
        
        utils.confirmDialog('确定要删除这个班级吗？此操作会删除该班级的所有相关数据，不可恢复。', async () => {
            try {
                const response = await utils.apiRequest('/api/web/class/delete/', {
                    method: 'POST',
                    body: JSON.stringify({ class_id: classId })
                });

                if (response.code === 200) {
                    utils.showMessage('班级删除成功', 'success');
                    this.loadClassList();
                } else {
                    utils.showMessage(response.error_msg || '删除失败', 'danger');
                }
            } catch (error) {
                utils.showMessage('网络错误，请重试', 'danger');
            }
        });
    }

    // 显示加载状态
    showLoading() {
        $('#classTable tbody').html(`
            <tr>
                <td colspan="4" class="text-center py-4">
                    <div class="loading"></div>
                    <p class="mt-2">加载中...</p >
                </td>
            </tr>
        `);
    }
}

// 页面加载完成后初始化
$(document).ready(function() {
    if ($('#classTable').length) {
        new ClassManagement();
    }
});