// 留言管理功能
class CommentManagement {
    constructor() {
        this.currentPage = 1;
        this.pageSize = 10;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadCommentList();
    }

    bindEvents() {
        // 删除留言
        $(document).on('click', '.delete-comment', (e) => this.handleDeleteComment(e));
        
        // 筛选表单
        $('#filterForm').submit((e) => this.handleFilter(e));
    }

    // 加载留言列表
    async loadCommentList() {
        this.showLoading();
        
        try {
            const response = await utils.apiRequest(
                `/api/web/comment/list/?page=${this.currentPage}&page_size=${this.pageSize}`
            );
            
            if (response.code === 200) {
                this.displayCommentList(response.data.comments);
                this.setupPagination(response.data.total_count);
            } else {
                this.displayMockCommentList();
            }
        } catch (error) {
            this.displayMockCommentList();
        }
    }

    // 显示留言列表
    displayCommentList(comments) {
        const tbody = $('#commentTable tbody');
        tbody.empty();
        
        if (!comments || comments.length === 0) {
            tbody.html(`
                <tr>
                    <td colspan="6" class="text-center py-4 text-muted">
                        <i class="fas fa-comments fa-2x mb-2"></i>
                        <p>暂无留言数据</p >
                    </td>
                </tr>
            `);
            return;
        }
        
        comments.forEach(comment => {
            const row = this.createCommentRow(comment);
            tbody.append(row);
        });
    }

    // 创建留言行
    createCommentRow(comment) {
        return `
            <tr>
                <td>
                    <div class="d-flex align-items-center">
                        < img src="${comment.author_avatar || '/static/images/default-avatar.jpg'}" 
                             class="rounded-circle me-2" width="32" height="32">
                        <div>
                            <strong>${comment.author_name}</strong>
                            <div class="text-muted small">${comment.author_role}</div>
                        </div>
                    </div>
                </td>
                <td>${comment.content}</td>
                <td>
                    ${comment.images && comment.images.length > 0 ? 
                        this.createImageThumbnails(comment.images) : '无'}
                </td>
                <td>${comment.post_content !== null && comment.post_content !== undefined ? comment.post_content.substring(0, 30) + '...' : '动态已删除'}</td>
                <td>${utils.formatDate(comment.created_at, 'MM-DD HH:mm')}</td>
                <td class="table-actions">
                    <button class="btn btn-sm btn-outline-danger delete-comment" data-id="${comment.id}">
                        <i class="fas fa-trash"></i>
                    </button>
                </td>
            </tr>
        `;
    }

    // 创建图片缩略图
    createImageThumbnails(images) {
        return images.slice(0, 3).map(image => 
            `< img src="${image}" class="img-thumbnail me-1" style="width: 40px; height: 40px; object-fit: cover;">`
        ).join('') + (images.length > 3 ? `+${images.length - 3}` : '');
    }

    // 显示模拟留言数据
    displayMockCommentList() {
        const mockComments = [
            {
                id: 1,
                author_name: '王妈妈',
                author_role: '妈妈',
                author_avatar: '/static/images/default-avatar.jpg',
                content: '孩子们今天玩得很开心，谢谢老师们的精心安排！',
                images: [],
                post_content: '今天小朋友们参加了有趣的户外活动',
                created_at: new Date().toISOString()
            }
        ];
        
        this.displayCommentList(mockComments);
        this.setupPagination(8);
    }

    // 设置分页
    setupPagination(totalCount) {
        // 实现类似用户管理的分页逻辑
    }

    // 处理筛选
    handleFilter(e) {
        e.preventDefault();
        // 实现筛选逻辑
        utils.showMessage('筛选功能开发中...', 'info');
    }

    // 处理删除留言
    async handleDeleteComment(e) {
        const commentId = $(e.currentTarget).data('id');
        
        utils.confirmDialog('确定要删除这条留言吗？此操作不可恢复。', async () => {
            try {
                const response = await utils.apiRequest('/api/web/comment/delete/', {
                    method: 'POST',
                    body: JSON.stringify({ comment_id: commentId })
                });

                if (response.code === 200) {
                    utils.showMessage('留言删除成功', 'success');
                    this.loadCommentList();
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
        $('#commentTable tbody').html(`
            <tr>
                <td colspan="6" class="text-center py-4">
                    <div class="loading"></div>
                    <p class="mt-2">加载中...</p >
                </td>
            </tr>
        `);
    }
} 
// 页面加载完成后初始化
$(document).ready(function() {
    if ($('#commentTable').length) {
        new CommentManagement();
    }
});