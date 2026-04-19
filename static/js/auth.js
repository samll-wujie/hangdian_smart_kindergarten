// 登录功能
class LoginManager {
    constructor() {
        this.init();
    }

    init() {
        this.bindEvents();
    }

    bindEvents() {
        $('#loginForm').submit((e) => this.handleLogin(e));
    }

    async handleLogin(e) {
        e.preventDefault();
        
        const phone = $('#phone').val().trim();
        const password = $('#password').val();
        const rememberMe = $('#rememberMe').is(':checked');

        // 验证输入
        if (!phone || !password) {
            utils.showMessage('请输入手机号和密码', 'warning');
            return;
        }

        if (!utils.validatePhone(phone)) {
            utils.showMessage('手机号格式不正确', 'warning');
            return;
        }

        const submitBtn = $('#loginForm button[type="submit"]');
        utils.setLoading(submitBtn, true, '登录中...');

        try {
            const response = await utils.apiRequest('/api/web/users/login/', {
                method: 'POST',
                body: JSON.stringify({ phone, password })
            });

            if (response.code === 200) {
                utils.showMessage('登录成功，正在跳转...', 'success');
                
                // 保存登录状态
                if (rememberMe) {
                    localStorage.setItem('rememberMe', 'true');
                }
                
                setTimeout(() => {
                    window.location.href = '/dashboard/';
                }, 1000);
            } else {
                utils.showMessage(response.error_msg || '登录失败', 'danger');
            }
        } catch (error) {
            utils.showMessage(error.message || '网络错误，请重试', 'danger');
        } finally {
            utils.setLoading(submitBtn, false);
        }
    }
}

// 注册功能
class RegisterManager {
    constructor() {
        this.init();
    }

    init() {
        this.bindEvents();
        this.setupAvatarPreview();
    }

    bindEvents() {
        $('#registerForm').submit((e) => this.handleRegister(e));
        $('#confirm_password').on('keyup', () => this.validatePasswordConfirm());
    }

    setupAvatarPreview() {
        utils.setupImagePreview($('#avatar'), $('#avatarPreview'));
    }

    validatePasswordConfirm() {
        const password = $('#password').val();
        const confirmPassword = $('#confirm_password').val();
        
        if (confirmPassword && password !== confirmPassword) {
            $('#confirm_password').addClass('is-invalid');
            return false;
        } else {
            $('#confirm_password').removeClass('is-invalid');
            return true;
        }
    }

    async handleRegister(e) {
        e.preventDefault();
        
        const formData = new FormData($('#registerForm')[0]);
        const password = $('#password').val();
        const confirmPassword = $('#confirm_password').val();

        // 验证密码确认
        if (!this.validatePasswordConfirm()) {
            utils.showMessage('两次输入的密码不一致', 'warning');
            return;
        }

        // 验证必填字段
        const requiredFields = ['school_name', 'school_address', 'teacher_name', 'phone', 'password'];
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

        const submitBtn = $('#registerForm button[type="submit"]');
        utils.setLoading(submitBtn, true, '注册中...');

        try {
            const response = await utils.apiRequest('/api/web/users/register/', {
                method: 'POST',
                body: formData,
                headers: {
                    'Content-Type': 'multipart/form-data',
                    'X-CSRFToken': utils.csrfToken
                }
            });

            const data = await response.json();

            if (data.code === 200) {
                utils.showMessage('注册成功，正在跳转到登录页面...', 'success');
                setTimeout(() => {
                    window.location.href = '/login/';
                }, 2000);
            } else {
                utils.showMessage(data.error_msg || '注册失败', 'danger');
            }
        } catch (error) {
            utils.showMessage('网络错误，请重试', 'danger');
        } finally {
            utils.setLoading(submitBtn, false);
        }
    }

    getFieldLabel(fieldName) {
        const labels = {
            'school_name': '幼儿园名称',
            'school_address': '幼儿园地址',
            'teacher_name': '园长姓名',
            'phone': '手机号',
            'password': '密码'
        };
        return labels[fieldName] || fieldName;
    }
}

// 页面加载完成后初始化
$(document).ready(function() {
    if ($('#loginForm').length) {
        new LoginManager();
    }
    
    if ($('#registerForm').length) {
        new RegisterManager();
    }
});