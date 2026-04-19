// 用户管理功能
class UserManagement {
    constructor() {
        this.currentPage = 1;
        this.pageSize = 10;
        this.filters = {};
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadUserList(1, 'staff'); // 加载教职工数据
        this.loadClasses();
    }

    bindEvents() {
        // 筛选表单提交
        $('#filterForm').submit((e) => this.handleFilter(e));
        
        // 创建用户表单提交
        $('#createUserForm').submit((e) => this.handleCreateUser(e));
        
        // 编辑用户表单提交
        $('#editUserForm').submit((e) => this.handleUpdateUser(e));
        
        // 用户类型变化
        $('#userType').change(() => this.handleUserTypeChange());
        
        // 模态框显示/隐藏事件
        $('#createUserModal').on('show.bs.modal', () => this.resetCreateForm());
        $('#createUserModal').on('hidden.bs.modal', () => this.resetCreateForm());
        $('#editUserModal').on('hidden.bs.modal', () => this.resetEditForm());
        
        // 分页事件
        $(document).on('click', '.page-link', (e) => this.handlePagination(e));
        
        // 操作按钮事件
        $(document).on('click', '.edit-user', (e) => this.handleEditUser(e));
        $(document).on('click', '.delete-user', (e) => this.handleDeleteUser(e));
        
        // Tab页切换事件
        $('#userTypeTabs a[data-bs-toggle="tab"]').on('shown.bs.tab', (e) => {
            const target = $(e.target).attr('href');
            if (target === '#parent-tab-pane') {
                // 切换到家长Tab页，加载家长数据
                this.loadUserList(1, 'parent');
            } else if (target === '#staff-tab-pane') {
                // 切换到教职工Tab页，加载教职工数据
                this.loadUserList(1, 'staff');
            }
        });
    }

    // 加载用户列表
    async loadUserList(page = 1, userType = 'staff') {
        this.currentPage = page;
        this.currentUserType = userType;
        
        this.showLoading(userType);
        
        try {
            const params = new URLSearchParams({
                page: page,
                page_size: this.pageSize,
                user_type: userType,
                ...this.filters
            });
            
            const response = await utils.apiRequest(`/api/web/users/user/list/?${params}`);
            
            if (response.code === 200) {
                this.displayUserList(response.data.users, userType);
                this.setupPagination(response.data.total_count, userType);
            } else {
                this.displayMockUserList(userType);
            }
        } catch (error) {
            this.displayMockUserList(userType);
        }
    }

    // 显示用户列表
    displayUserList(users, userType) {
        const tableId = userType === 'staff' ? '#staffTable' : '#parentTable';
        const tbody = $(`${tableId} tbody`);
        tbody.empty();
        
        if (!users || users.length === 0) {
            tbody.html(`
                <tr>
                    <td colspan="${userType === 'staff' ? '6' : '7'}" class="text-center py-4 text-muted">
                        <i class="fas fa-users fa-2x mb-2"></i>
                        <p>暂无${userType === 'staff' ? '教职工' : '家长'}数据</p >
                    </td>
                </tr>
            `);
            return;
        }
        
        users.forEach(user => {
            const statusBadge = user.status === 'active' ? 
                '<span class="badge bg-success">活跃</span>' : 
                '<span class="badge bg-secondary">禁用</span>';
            
            // 家长昵称化显示：幼儿名 + 关系
            const displayName = userType === 'parent' && user.child_name ? 
                `${user.child_name}${this.getRoleDisplayName(user.role_value)}` : 
                user.name;
            
            let row;
            if (userType === 'staff') {
                // 教职工行
                row = `
                    <tr>
                        <td>
                            <div class="d-flex align-items-center">
                                < img src="${user.avatar || '/static/images/default-avatar.jpg'}" 
                                     class="rounded-circle me-2" width="32" height="32">
                                ${user.name}
                            </div>
                        </td>
                        <td>${user.phone}</td>
                        <td>${user.role}</td>
                        <td>${user.class_name || '-'}</td>
                        <td>${statusBadge}</td>
                        <td class="table-actions">
                            <button class="btn btn-sm btn-outline-primary edit-user" data-id="${user.id}">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button class="btn btn-sm btn-outline-danger delete-user" data-id="${user.id}">
                                <i class="fas fa-trash"></i>
                            </button>
                        </td>
                    </tr>
                `;
            } else {
                // 家长行
                row = `
                    <tr>
                        <td>
                            <div class="d-flex align-items-center">
                                < img src="${user.avatar || '/static/images/default-avatar.jpg'}" 
                                     class="rounded-circle me-2" width="32" height="32">
                                ${displayName}
                            </div>
                        </td>
                        <td>${user.phone}</td>
                        <td>${user.role}</td>
                        <td>${user.child_name || '-'}</td>
                        <td>${user.class_name || '-'}</td>
                        <td>${statusBadge}</td>
                        <td class="table-actions">
                            <button class="btn btn-sm btn-outline-primary edit-user" data-id="${user.id}">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button class="btn btn-sm btn-outline-danger delete-user" data-id="${user.id}">
                                <i class="fas fa-trash"></i>
                            </button>
                        </td>
                    </tr>
                `;
            }
            
            tbody.append(row);
        });
    }

    // 显示模拟用户数据
    displayMockUserList(userType) {
        let mockUsers;
        
        if (userType === 'staff') {
            mockUsers = [
                {
                    id: 1,
                    name: '张园长',
                    phone: '13800138000',
                    role: '园长',
                    class_name: '',
                    child_name: '',
                    status: 'active',
                    avatar: '/static/images/default-avatar.jpg'
                },
                {
                    id: 2,
                    name: '李老师',
                    phone: '13800138001',
                    role: '主教师',
                    class_name: '小一班',
                    child_name: '',
                    status: 'active',
                    avatar: '/static/images/default-avatar.jpg'
                },
                {
                    id: 3,
                    name: '王老师',
                    phone: '13800138002',
                    role: '副教师',
                    class_name: '小一班',
                    child_name: '',
                    status: 'active',
                    avatar: '/static/images/default-avatar.jpg'
                }
            ];
        } else {
            mockUsers = [
                {
                    id: 4,
                    name: '王芳',
                    phone: '13800138003',
                    role: '妈妈',
                    class_name: '小一班',
                    child_name: '王小宝',
                    status: 'active',
                    avatar: '/static/images/default-avatar.jpg'
                },
                {
                    id: 5,
                    name: '李强',
                    phone: '13800138004',
                    role: '爸爸',
                    class_name: '小二班',
                    child_name: '李小明',
                    status: 'active',
                    avatar: '/static/images/default-avatar.jpg'
                }
            ];
        }
        
        this.displayUserList(mockUsers, userType);
        this.setupPagination(20, userType);
    }

    // 设置分页
    setupPagination(totalCount, userType) {
        const totalPages = Math.ceil(totalCount / this.pageSize);
        const paginationId = userType === 'staff' ? '#staffPagination' : '#parentPagination';
        const pagination = $(paginationId);
        pagination.empty();
        
        if (totalPages <= 1) return;
        
        // 上一页
        if (this.currentPage > 1) {
            pagination.append(`
                <li class="page-item">
                    <a class="page-link" href=" " data-page="${this.currentPage - 1}" data-user-type="${userType}">
                        <i class="fas fa-chevron-left"></i>
                    </a >
                </li>
            `);
        }

        // 页码
        const startPage = Math.max(1, this.currentPage - 2);
        const endPage = Math.min(totalPages, startPage + 4);
        
        for (let i = startPage; i <= endPage; i++) {
            const active = i === this.currentPage ? 'active' : '';
            pagination.append(`
                <li class="page-item ${active}">
                    <a class="page-link" href=" " data-page="${i}" data-user-type="${userType}">${i}</a >
                </li>
            `);
        }
        
        // 下一页
        if (this.currentPage < totalPages) {
            pagination.append(`
                <li class="page-item">
                    <a class="page-link" href="#" data-page="${this.currentPage + 1}" data-user-type="${userType}">
                        <i class="fas fa-chevron-right"></i>
                    </a >
                </li>
            `);
        }
    }

    // 获取角色显示名称（用于家长昵称化）
    getRoleDisplayName(role) {
        const roleMap = {
            'mother': '妈妈',
            'father': '爸爸',
            'grandpa': '爷爷',
            'grandma': '奶奶',
            'grandma_m': '姥姥',
            'grandpa_m': '姥爷',
            'brother': '哥哥',
            'sister': '姐姐'
        };
        return roleMap[role] || role;
    }

    // 处理筛选
    handleFilter(e) {
        e.preventDefault();
        
        this.filters = {
            role: $('#roleFilter').val(),
            class_name: $('#classFilter').val(),
            keyword: $('#searchKeyword').val()
        };
        
        // 分别加载教职工和家长的数据
        this.loadUserList(1, 'staff');
        this.loadUserList(1, 'parent');
    }

    // 处理用户类型变化
    handleUserTypeChange() {
        const userType = $('#userType').val();
        const roleSelect = $('#role');
        const childNameField = $('#childNameField');
        
        roleSelect.empty().append('<option value="">请选择角色</option>');
        
        if (userType === 'staff') {
            // 教职工角色
            const staffRoles = [
                { value: 'principal', name: '园长' },
                { value: 'head_teacher', name: '主教师' },
                { value: 'assistant_teacher', name: '副教师' }
            ];
            staffRoles.forEach(role => {
                roleSelect.append(`<option value="${role.value}">${role.name}</option>`);
            });
            childNameField.hide();
        } else if (userType === 'parent') {
            // 家长角色
            const parentRoles = [
                { value: 'mother', name: '妈妈' },
                { value: 'father', name: '爸爸' },
                { value: 'grandpa', name: '爷爷' },
                { value: 'grandma', name: '奶奶' },
                { value: 'grandma_m', name: '姥姥' },
                { value: 'grandpa_m', name: '姥爷' },
                { value: 'brother', name: '哥哥' },
                { value: 'sister', name: '姐姐' }
            ];
            parentRoles.forEach(role => {
                roleSelect.append(`<option value="${role.value}">${role.name}</option>`);
            });
            childNameField.show();
        } else {
            childNameField.hide();
        }
    }

    // 处理创建用户
    async handleCreateUser(e) {
        e.preventDefault();
        
        const formData = new FormData($('#createUserForm')[0]);
        
        // 验证必填字段
        const requiredFields = ['user_type', 'name', 'phone', 'role'];
        for (const field of requiredFields) {
            if (!formData.get(field)) {
                utils.showMessage(`请填写${this.getFieldLabel(field)}`, 'warning');
                return;
            }
        }
        
        if (!utils.validatePhone(formData.get('phone'))) {
            utils.showMessage('手机号格式不正确', 'warning');
            return;
        }

        const submitBtn = $('#createUserForm button[type="submit"]');
        utils.setLoading(submitBtn, true, '创建中...');

        try {
            const response = await fetch('/api/web/users/user/create/', {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': utils.csrfToken
                }
            });

            const data = await response.json();

            if (data.code === 200) {
                utils.showMessage('用户创建成功', 'success');
                $('#createUserModal').modal('hide');
                this.loadUserList(this.currentPage);
            } else {
                utils.showMessage(data.error_msg || '创建失败', 'danger');
            }
        } catch (error) {
            utils.showMessage('网络错误，请重试', 'danger');
        } finally {
            utils.setLoading(submitBtn, false);
        }
    }

    // 处理编辑用户
    async handleEditUser(e) {
        const userId = $(e.currentTarget).data('id');
        await this.loadUserInfo(userId);
        $('#editUserModal').modal('show');
    }

    // 加载用户信息
    async loadUserInfo(userId) {
        try {
            // 这里应该调用API获取用户信息，暂时使用模拟数据
            const mockUser = {
                id: userId,
                user_type: 'staff',
                name: '李老师',
                phone: '13800138001',
                role: 'head_teacher',
                avatar: '/static/images/default-avatar.jpg',
                class_name: '小一班',
                child_name: ''
            };

            this.populateEditForm(mockUser);
        } catch (error) {
            utils.showMessage('加载用户信息失败', 'danger');
        }
    }

    // 填充编辑表单
    populateEditForm(user) {
        // 设置用户ID
        $('#edit_user_id').val(user.id);
        
        // 设置基本信息
        $('#edit_userType').val(user.user_type);
        $('#edit_name').val(user.name);
        $('#edit_phone').val(user.phone);
        
        // 设置角色
        const roleSelect = $('#edit_role');
        roleSelect.empty().append('<option value="">请选择角色</option>');
        
        if (user.user_type === 'staff') {
            // 教职工角色
            const staffRoles = [
                { value: 'principal', name: '园长' },
                { value: 'head_teacher', name: '主教师' },
                { value: 'assistant_teacher', name: '副教师' }
            ];
            staffRoles.forEach(role => {
                roleSelect.append(`<option value="${role.value}">${role.name}</option>`);
            });
            $('#edit_childNameField').hide();
        } else if (user.user_type === 'parent') {
            // 家长角色
            const parentRoles = [
                { value: 'mother', name: '妈妈' },
                { value: 'father', name: '爸爸' },
                { value: 'grandpa', name: '爷爷' },
                { value: 'grandma', name: '奶奶' },
                { value: 'grandma_m', name: '姥姥' },
                { value: 'grandpa_m', name: '姥爷' },
                { value: 'brother', name: '哥哥' },
                { value: 'sister', name: '姐姐' }
            ];
            parentRoles.forEach(role => {
                roleSelect.append(`<option value="${role.value}">${role.name}</option>`);
            });
            $('#edit_childNameField').show();
            $('#edit_child_name').val(user.child_name);
        }
        
        // 设置当前角色选中
        roleSelect.val(user.role);
        
        // 设置班级
        const classSelect = $('#edit_class_name');
        classSelect.val(user.class_name || '');
        
        // 设置头像
        if (user.avatar) {
            $('#current_avatar').html(`<img src="${user.avatar}" width="64" height="64" class="rounded-circle">`);
        } else {
            $('#current_avatar').html('<p>当前无头像</p>');
        }
    }

    // 处理删除用户
    async handleDeleteUser(e) {
        const userId = $(e.currentTarget).data('id');
        
        utils.confirmDialog('确定要删除这个用户吗？此操作不可恢复。', async () => {
            try {
                const response = await utils.apiRequest('/api/web/users/user/delete/', {
                    method: 'POST',
                    body: JSON.stringify({ user_id: userId })
                });

                if (response.code === 200) {
                    utils.showMessage('用户删除成功', 'success');
                    this.loadUserList(this.currentPage);
                } else {
                    utils.showMessage(response.error_msg || '删除失败', 'danger');
                }
            } catch (error) {
                utils.showMessage('网络错误，请重试', 'danger');
            }
        });
    }

    // 加载班级列表
    async loadClasses() {
        try {
            const response = await utils.apiRequest('/api/web/classes/class/list/');
            if (response.code === 200) {
                this.populateClassSelect(response.data);
            } else {
                this.populateMockClasses();
            }
        } catch (error) {
            this.populateMockClasses();
        }
    }

    // 填充班级选择框
    populateClassSelect(classes) {
        const select = $('#classFilter, #class_name');
        select.empty().append('<option value="">全部班级</option>');
        
        classes.forEach(cls => {
            select.append(`<option value="${cls.class_name}">${cls.class_name}</option>`);
        });
    }

    // 填充模拟班级数据
    populateMockClasses() {
        const mockClasses = ['小一班', '小二班', '中一班', '中二班', '大一班', '大二班'];
        this.populateClassSelect(mockClasses.map(name => ({ class_name: name })));
    }

    // 重置创建表单
    resetCreateForm() {
        $('#createUserForm')[0].reset();
        $('#avatarPreview').empty();
        $('#childNameField').hide();
    }

    // 重置编辑表单
    resetEditForm() {
        $('#editUserForm')[0].reset();
        $('#edit_avatarPreview').empty();
        $('#current_avatar').empty();
        $('#edit_childNameField').hide();
    }

    // 处理更新用户
    async handleUpdateUser(e) {
        e.preventDefault();
        
        const formData = new FormData($('#editUserForm')[0]);
        
        // 验证必填字段
        const requiredFields = ['user_id', 'name', 'phone'];
        for (const field of requiredFields) {
            if (!formData.get(field)) {
                utils.showMessage(`请填写${this.getFieldLabel(field)}`, 'warning');
                return;
            }
        }
        
        if (!utils.validatePhone(formData.get('phone'))) {
            utils.showMessage('手机号格式不正确', 'warning');
            return;
        }

        const submitBtn = $('#editUserForm button[type="submit"]');
        utils.setLoading(submitBtn, true, '保存中...');

        try {
            const response = await fetch('/api/web/users/user/update/', {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': utils.csrfToken
                }
            });

            const data = await response.json();

            if (data.code === 200) {
                utils.showMessage('用户信息更新成功', 'success');
                $('#editUserModal').modal('hide');
                this.loadUserList(this.currentPage);
            } else {
                utils.showMessage(data.error_msg || '更新失败', 'danger');
            }
        } catch (error) {
            utils.showMessage('网络错误，请重试', 'danger');
        } finally {
            utils.setLoading(submitBtn, false);
        }
    }

    // 显示加载状态
    showLoading(userType) {
        const tableId = userType === 'staff' ? '#staffTable' : '#parentTable';
        const colSpan = userType === 'staff' ? '6' : '7';
        const tbody = $(`${tableId} tbody`);
        
        tbody.html(`
            <tr>
                <td colspan="${colSpan}" class="text-center py-4">
                    <div class="loading"></div>
                    <p class="mt-2">加载中...</p >
                </td>
            </tr>
        `);
    }

    // 处理分页
    handlePagination(e) {
        e.preventDefault();
        const aTag = $(e.target).closest('a');
        const page = aTag.data('page');
        const userType = aTag.data('user-type');
        
        if (page && userType) {
            this.loadUserList(page, userType);
        }
    }

    getFieldLabel(fieldName) {
        const labels = {
            'user_type': '用户类型',
            'name': '姓名',
            'phone': '手机号',
            'role': '角色'
        };
        return labels[fieldName] || fieldName;
    }
}

// 页面加载完成后初始化
$(document).ready(function() {
    if ($('#staffTable').length || $('#parentTable').length) {
        new UserManagement();
    }
});