// 主入口文件
$(document).ready(function() {
    // 初始化所有页面功能
    initializePage();
    
    // 设置全局AJAX错误处理
    setupGlobalErrorHandling();
    
    // 初始化导航激活状态
    setupNavigation();
});

// 初始化页面功能
function initializePage() {
    // 根据当前页面初始化相应的功能模块
    const path = window.location.pathname;
    
    switch (path) {
        case '/dashboard/':
            // 仪表盘已在dashboard.js中初始化
            break;
        case '/users/management/':
            // 用户管理已在user-management.js中初始化
            break;
        case '/classes/':
            // 班级管理已在class-management.js中初始化
            break;
        case '/posts/':
            // 动态管理已在post-management.js中初始化
            break;
        case '/food/':
            // 食谱管理已在food-management.js中初始化
            break;
        case '/lessons/':
            // 教学管理已在lesson-management.js中初始化
            break;
        case '/comments/':
            // 留言管理已在comment-management.js中初始化
            break;
    }
}

// 设置全局错误处理
function setupGlobalErrorHandling() {
    $(document).ajaxError(function(event, jqXHR, ajaxSettings, thrownError) {
        if (jqXHR.status === 401) {
            utils.showMessage('登录已过期，请重新登录', 'warning');
            setTimeout(() => {
                window.location.href = '/login/';
            }, 2000);
        } else if (jqXHR.status === 403) {
            utils.showMessage('权限不足', 'danger');
        } else if (jqXHR.status === 500) {
            utils.showMessage('服务器错误，请稍后重试', 'danger');
        }
    });
}

// 设置导航激活状态
function setupNavigation() {
    const currentPath = window.location.pathname;
    $('.sidebar .nav-link').each(function() {
        const linkPath = $(this).attr('href');
        if (currentPath === linkPath) {
            $(this).addClass('active');
        } else {
            $(this).removeClass('active');
        }
    });
}

// 全局键盘快捷键
$(document).keydown(function(e) {
    // Ctrl + S 阻止默认保存行为
    if (e.ctrlKey && e.key === 's') {
        e.preventDefault();
        utils.showMessage('请使用页面上的保存按钮', 'info');
    }
});

// 页面离开确认
window.addEventListener('beforeunload', function (e) {
    const forms = $('form');
    let hasUnsavedChanges = false;
    
    forms.each(function() {
        if ($(this).hasClass('dirty')) {
            hasUnsavedChanges = true;
            return false;
        }
    });
    
    if (hasUnsavedChanges) {
        e.preventDefault();
        e.returnValue = '';
    }
});

// 标记表单为已修改
$(document).on('input', 'form input, form textarea, form select', function() {
    $(this).closest('form').addClass('dirty');
});

// 表单提交后清除脏数据标记
$(document).on('submit', 'form', function() {
    $(this).removeClass('dirty');
});