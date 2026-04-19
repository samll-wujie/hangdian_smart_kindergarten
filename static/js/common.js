// 通用工具函数库
class KindergartenUtils {
    constructor() {
        this.apiBase = '/api/web/';
        this.csrfToken = this.getCSRFToken();
    }

    // 获取CSRF Token
    getCSRFToken() {
        const cookieValue = document.cookie
            .split('; ')
            .find(row => row.startsWith('csrftoken='))
            ?.split('=')[1];
        return cookieValue || '';
    }

    // 统一API请求方法
    async apiRequest(url, options = {}) {
        // 创建基础选项
        const baseOptions = {
            credentials: 'same-origin'
        };

        // 创建请求头
        const headers = {
            'X-CSRFToken': this.csrfToken,
        };

        // 如果不是FormData，设置Content-Type为application/json
        if (!(options.body instanceof FormData)) {
            headers['Content-Type'] = 'application/json';
        }

        // 合并用户提供的请求头
        const finalHeaders = { ...headers, ...options.headers };

        // 创建最终的请求选项
        const mergedOptions = { 
            ...baseOptions, 
            ...options,
            headers: finalHeaders
        };
        
        // 对于POST、PUT、PATCH请求，如果是FormData，添加CSRF令牌
        const method = mergedOptions.method?.toUpperCase() || 'GET';
        if (['POST', 'PUT', 'PATCH'].includes(method) && mergedOptions.body instanceof FormData) {
            mergedOptions.body.append('csrfmiddlewaretoken', this.csrfToken);
        }
        
        try {
            const response = await fetch(url, mergedOptions);
            
            // 尝试解析JSON响应
            let data;
            try {
                data = await response.json();
            } catch (jsonError) {
                // 如果不是JSON响应，创建一个包含状态信息的对象
                data = {
                    code: response.status,
                    error_msg: `请求失败 (${response.status}): ${response.statusText}`
                };
            }
            
            // 检查响应状态
            if (!response.ok) {
                throw new Error(data.error_msg || `请求失败 (${response.status})`);
            }
            
            return data;
        } catch (error) {
            // 统一错误处理
            if (error.name === 'TypeError' && error.message.includes('Failed to fetch')) {
                throw new Error('网络连接失败，请检查网络设置');
            }
            console.error('API请求错误:', error);
            throw error;
        }
    }

    // 显示消息提示
    showMessage(message, type = 'info', duration = 3000) {
        const messageId = 'message-' + Date.now();
        const alertClass = `alert-${type}`;
        
        const messageHtml = `
            <div id="${messageId}" class="alert ${alertClass} alert-dismissible fade show position-fixed" 
                 style="top: 20px; right: 20px; z-index: 1050; min-width: 300px;">
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
        
        $('body').append(messageHtml);
        
        setTimeout(() => {
            $(`#${messageId}`).alert('close');
        }, duration);
    }

    // 格式化日期
    formatDate(date, format = 'YYYY-MM-DD') {
        const d = new Date(date);
        const year = d.getFullYear();
        const month = String(d.getMonth() + 1).padStart(2, '0');
        const day = String(d.getDate()).padStart(2, '0');
        const hours = String(d.getHours()).padStart(2, '0');
        const minutes = String(d.getMinutes()).padStart(2, '0');
        const seconds = String(d.getSeconds()).padStart(2, '0');

        return format
            .replace('YYYY', year)
            .replace('MM', month)
            .replace('DD', day)
            .replace('HH', hours)
            .replace('mm', minutes)
            .replace('ss', seconds);
    }

    // 获取当前周的周一日期
    getCurrentWeekMonday() {
        const today = new Date();
        const day = today.getDay();
        const diff = today.getDate() - day + (day === 0 ? -6 : 1);
        return new Date(today.setDate(diff));
    }

    // 验证手机号格式
    validatePhone(phone) {
        const phoneRegex = /^1[3-9]\d{9}$/;
        return phoneRegex.test(phone);
    }

    // 加载下拉框选项
    async loadSelectOptions(selectElement, url, valueField = 'id', textField = 'name') {
        try {
            const data = await this.apiRequest(url);
            if (data.code === 200) {
                selectElement.empty().append('<option value="">请选择</option>');
                data.data.forEach(item => {
                    selectElement.append(`<option value="${item[valueField]}">${item[textField]}</option>`);
                });
            }
        } catch (error) {
            console.error('加载选项失败:', error);
        }
    }

    // 图片预览功能
    setupImagePreview(inputElement, previewElement) {
        inputElement.change(function(e) {
            const file = e.target.files[0];
            if (file) {
                if (!file.type.startsWith('image/')) {
                    this.showMessage('请选择图片文件', 'warning');
                    return;
                }
                
                if (file.size > 2 * 1024 * 1024) {
                    this.showMessage('图片大小不能超过2MB', 'warning');
                    return;
                }

                const reader = new FileReader();
                reader.onload = function(e) {
                    previewElement.html(`< img src="${e.target.result}" class="img-thumbnail" style="max-height: 200px;">`);
                };
                reader.readAsDataURL(file);
            }
        });
    }

    // 确认对话框
    confirmDialog(message, confirmCallback, cancelCallback) {
        if (window.confirm(message)) {
            if (confirmCallback) confirmCallback();
        } else {
            if (cancelCallback) cancelCallback();
        }
    }

    // 加载中状态
    setLoading(element, isLoading, loadingText = '加载中...') {
        if (isLoading) {
            element.prop('disabled', true);
            const originalHtml = element.html();
            element.data('original-html', originalHtml);
            element.html(`<div class="loading me-2"></div>${loadingText}`);
        } else {
            element.prop('disabled', false);
            const originalHtml = element.data('original-html');
            if (originalHtml) {
                element.html(originalHtml);
            }
        }
    }
}

// 全局工具实例
const utils = new KindergartenUtils();