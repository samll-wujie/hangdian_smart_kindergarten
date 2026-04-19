// 动态管理功能
class PostManagement {
    constructor() {
        this.currentPage = 1;
        this.pageSize = 10;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadPostList();
        this.setupImageUpload();
    }

    bindEvents() {
        // 发布动态表单提交
        $('#createPostForm').submit((e) => this.handleCreatePost(e));
        
        // 修改动态表单提交
        $('#updatePostForm').submit((e) => this.handleUpdatePost(e));
        
        // 筛选表单提交
        $('#filterForm').submit((e) => {
            e.preventDefault();
            this.currentPage = 1;
            this.loadPostList();
        });
        
        // 图片上传
        $('#postImages').change(() => this.handleImageSelection());
        $('#updateImages').change(() => this.handleUpdateImageSelection());
        
        // 视频上传
        $('#postVideo').change(() => this.handleVideoSelection());
        $('#updateVideo').change(() => this.handleUpdateVideoSelection());
        
        // 话题标签输入
        $('#postTopics').on('keypress', (e) => this.handleTopicInput(e));
        $('#updateTopics').on('keypress', (e) => this.handleUpdateTopicInput(e));
        
        // 操作按钮事件
        $(document).on('click', '.review-post', (e) => this.handleReviewPost(e));
        $(document).on('click', '.delete-post', (e) => this.handleDeletePost(e));
        $(document).on('click', '.view-comments', (e) => this.handleViewComments(e));
        $(document).on('click', '.edit-post', (e) => this.handleEditPost(e));
    }

    // 加载动态列表
    async loadPostList() {
        this.showLoading();
        
        const status = $('#statusFilter').val();
        const author = $('#authorFilter').val();
        const topic = $('#topicFilter').val();
        
        try {
            const response = await utils.apiRequest(`/api/web/post/list/?page=${this.currentPage}&page_size=${this.pageSize}&status=${status}&author=${author}&topic=${topic}`);
            
            if (response && response.code === 200) {
                this.displayPostTable(response.data.posts);
                this.renderPagination(response.data.pagination);
            } else {
                utils.showMessage(response.error_msg || '加载动态失败', 'danger');
                this.displayEmptyTable();
            }
        } catch (error) {
            utils.showMessage(error.message || '网络错误，请重试', 'danger');
            this.displayEmptyTable();
        }
    }
    
    // 显示动态表格
    displayPostTable(posts) {
        const tbody = $('#postTable tbody');
        tbody.empty();
        
        console.log('Received posts:', posts);
        
        if (!posts || posts.length === 0) {
            this.displayEmptyTable();
            return;
        }
        
        posts.forEach(post => {
            console.log('Processing post:', post);
            const row = this.createPostTableRow(post);
            tbody.append(row);
        });
    }
    
    // 显示空表格
    displayEmptyTable() {
        const tbody = $('#postTable tbody');
        tbody.html(`
            <tr>
                <td colspan="9" class="text-center text-muted py-4">
                    <i class="fas fa-newspaper fa-2x mb-2"></i>
                    <p>暂无动态</p>
                </td>
            </tr>
        `);
        $('#pagination').empty();
    }

    // 创建动态表格行
    createPostTableRow(post) {
        // 内容截断为50字
        const content = post.preview_content || post.content;
        const truncatedContent = content ? content.substring(0, 50) + (content.length > 50 ? '...' : '') : '';
        
        // 图片预览
        let imagePreview = '';
        try {
            // 尝试将images转换为数组，添加更健壮的容错处理
            let imagesArray = [];
            
            // 首先检查是否有图片数据
            if (post.images) {
                // 如果是字符串，尝试解析为JSON
                if (typeof post.images === 'string') {
                    try {
                        imagesArray = JSON.parse(post.images);
                    } catch (parseError) {
                        // 如果解析失败，检查是否是单个图片URL
                        if (post.images.trim().startsWith('http') || post.images.trim().startsWith('/media/') || post.images.trim().startsWith('/static/')) {
                            imagesArray = [post.images.trim()];
                        }
                    }
                } else if (Array.isArray(post.images)) {
                    // 如果已经是数组，直接使用
                    imagesArray = post.images;
                } else if (typeof post.images === 'object' && post.images !== null) {
                    // 如果是对象，检查是否有URL属性或其他图片链接属性
                    if (post.images.url) {
                        imagesArray = [post.images.url];
                    } else {
                        // 尝试获取对象的所有值
                        imagesArray = Object.values(post.images).filter(val => typeof val === 'string' && val.trim());
                    }
                }
            }
            
            // 确保是数组且有图片
            imagesArray = imagesArray.filter(img => typeof img === 'string' && img.trim());
            
            console.log('Images array:', imagesArray);
            
            if (imagesArray.length > 0) {
                imagePreview = '<div class="image-preview-container">';
                imagesArray.slice(0, 3).forEach((image, index) => {
                    // 确保图片URL是完整的
                    let imgUrl = image;
                    if (!imgUrl.startsWith('http') && !imgUrl.startsWith('/')) {
                        imgUrl = '/' + imgUrl;
                    }
                    
                    console.log('Image URL:', imgUrl);
                    
                    imagePreview += `<img src="${imgUrl}" class="img-thumbnail img-preview" style="width: 60px; height: 60px; object-fit: cover; margin-right: 5px; cursor: pointer;" data-bs-toggle="modal" data-bs-target="#imagePreviewModal" onclick="showImagePreview('${imgUrl}')">`;
                });
                if (imagesArray.length > 3) {
                    imagePreview += `<div class="more-images-count">+${imagesArray.length - 3}</div>`;
                }
                imagePreview += '</div>';
            } else {
                // 显示图片数量
                imagePreview = `${imagesArray.length}张`;
            }
        } catch (error) {
            // 发生错误时显示友好信息
            console.error('图片预览解析错误:', error);
            imagePreview = '无图片';
        }
        
        return '<tr>' +
            '<td>' + truncatedContent + '</td>' +
            '<td>' + imagePreview + '</td>' +
            '<td>' + (post.video_url ? '有' : '无') + '</td>' +
            '<td>' + (post.topic_names && post.topic_names.length ? post.topic_names.join(', ') : '') + '</td>' +
            '<td>' + (post.author_info && post.author_info.name ? post.author_info.name : '') + '</td>' +
            '<td>' + (post.created_at ? utils.formatDate(post.created_at, 'YYYY-MM-DD HH:mm') : '') + '</td>' +
            '<td><span class="badge ' + this.getStatusBadgeClass(post.status) + '">' + this.getStatusText(post.status) + '</span></td>' +
            '<td>' +
                '<button class="btn btn-sm btn-outline-primary edit-post" data-id="' + post.id + '" data-bs-toggle="modal" data-bs-target="#updatePostModal">修改</button>' +
                '<button class="btn btn-sm btn-outline-danger delete-post" data-id="' + post.id + '">删除</button>' +
            '</td>' +
        '</tr>';
    }

    // 格式化内容中的话题
    formatContentWithTopics(content, topics) {
        if (!topics || topics.length === 0) return content;
        
        let formattedContent = content;
        topics.forEach(topic => {
            const topicTag = `#${topic}`;
            if (formattedContent.includes(topicTag)) {
                formattedContent = formattedContent.replace(
                    topicTag, 
                    `<span class="badge bg-primary">${topicTag}</span>`
                );
            }
        });
        
        return formattedContent;
    }

    // 创建图片画廊
    createImageGallery(images) {
        let galleryHtml = '<div class="post-images mt-3">';
        
        if (!images || !images.length) {
            return galleryHtml + '</div>';
        }
        
        images.slice(0, 9).forEach((image, index) => {
            if (index < 4) {
                galleryHtml += `
                    <img src="${image}" class="img-thumbnail me-2 mb-2" 
                         style="width: 100px; height: 100px; object-fit: cover;"
                         data-bs-toggle="modal" data-bs-target="#imageModal"
                         onclick="openImageModal('${image}')">
                `;
            }
        });
        
        if (images.length > 4) {
            galleryHtml += `
                <div class="d-inline-block position-relative">
                    <img src="${images[4]}" class="img-thumbnail" 
                         style="width: 100px; height: 100px; object-fit: cover; opacity: 0.7;">
                    <div class="position-absolute top-50 start-50 translate-middle text-white fw-bold">
                        +${images.length - 4}
                    </div>
                </div>
            `;
        }
        
        galleryHtml += '</div>';
        return galleryHtml;
    }

    // 创建视频播放器
    createVideoPlayer(videoUrl) {
        return `
            <div class="post-video mt-3">
                <video controls class="rounded" style="max-width: 300px; max-height: 200px;">
                    <source src="${videoUrl}">
                    您的浏览器不支持视频播放
                </video>
            </div>
        `;
    }

    // 获取状态徽章类
    getStatusBadgeClass(status) {
        const classes = {
            'approved': 'bg-success',
            'pending': 'bg-warning',
            'rejected': 'bg-danger'
        };
        return classes[status] || 'bg-secondary';
    }
    
    // 获取状态文本
    getStatusText(status) {
        const texts = {
            'approved': '已发布',
            'pending': '待审核',
            'rejected': '已拒绝'
        };
        return texts[status] || '未知';
    }

    // 显示模拟动态数据
    displayMockPostList() {
        const mockPosts = [
            {
                id: 1,
                author_name: '李老师',
                author_role: '主教师',
                author_avatar: '/static/images/default-avatar.jpg',
                content: '今天小朋友们参加了有趣的户外活动，大家玩得非常开心！',
                images: [
                    '/static/images/default-avatar.jpg',
                    '/static/images/default-avatar.jpg'
                ],
                topics: ['户外活动', '游戏时光'],
                status: 'published',
                created_at: new Date().toISOString(),
                comment_count: 5
            }
        ];
        
        this.displayPostList(mockPosts);
        this.setupPagination(15);
    }

    // 渲染分页
    renderPagination(pagination) {
        const paginationContainer = $('#pagination');
        paginationContainer.empty();
        
        if (!pagination) return;
        
        // 上一页
        if (pagination.has_prev) {
            const prevLi = document.createElement('li');
            prevLi.className = 'page-item';
            prevLi.innerHTML = `<a class="page-link" href="#" onclick="postManagement.loadPage(${pagination.current_page - 1})">上一页</a>`;
            paginationContainer.append(prevLi);
        }
        
        // 页码
        for (let i = pagination.start_page; i <= pagination.end_page; i++) {
            const li = document.createElement('li');
            li.className = `page-item ${i === pagination.current_page ? 'active' : ''}`;
            li.innerHTML = `<a class="page-link" href="#" onclick="postManagement.loadPage(${i})">${i}</a>`;
            paginationContainer.append(li);
        }
        
        // 下一页
        if (pagination.has_next) {
            const nextLi = document.createElement('li');
            nextLi.className = 'page-item';
            nextLi.innerHTML = `<a class="page-link" href="#" onclick="postManagement.loadPage(${pagination.current_page + 1})">下一页</a>`;
            paginationContainer.append(nextLi);
        }
    }
    
    // 加载指定页码
    loadPage(page) {
        this.currentPage = page;
        this.loadPostList();
    }

    // 处理发布动态
    async handleCreatePost(e) {
        e.preventDefault();
        
        const content = $('#postContent').val().trim();
        const topics = this.getTopicsFromInput();
        const imageFiles = $('#postImages')[0].files;
        const videoFile = $('#postVideo')[0].files[0];
        
        // 验证表单
        if (!content && imageFiles.length === 0 && !videoFile) {
            utils.showMessage('内容不能为空', 'warning');
            return;
        }
        
        if (content.length > 100) {
            utils.showMessage('动态内容不能超过100个字', 'warning');
            return;
        }

        const formData = new FormData();
        formData.append('content', content);
        // 对于topics，需要分别添加每个话题
        if (topics.length > 0) {
            topics.forEach(topic => {
                formData.append('topics', topic);
            });
        }
        
        // 添加图片
        for (let i = 0; i < imageFiles.length; i++) {
            formData.append('images', imageFiles[i]);
        }
        
        // 添加视频
        if (videoFile) {
            formData.append('video', videoFile);
        }

        const submitBtn = $('#createPostForm button[type="submit"]');
        utils.setLoading(submitBtn, true, '发布中...');

        try {
            const response = await utils.apiRequest('/api/web/post/create/', {
                method: 'POST',
                body: formData
            });

            if (response && response.code === 200) {
                utils.showMessage('动态发布成功', 'success');
                $('#createPostModal').modal('hide');
                this.resetCreateForm();
                this.loadPostList();
            } else {
                utils.showMessage(response.error_msg || '发布失败', 'danger');
            }
        } catch (error) {
            utils.showMessage(error.message || '网络错误，请重试', 'danger');
        } finally {
            utils.setLoading(submitBtn, false);
        }
    }

    // 从输入框获取话题
    getTopicsFromInput() {
        const topicsText = $('#postTopics').val();
        return topicsText.split(',').map(topic => topic.trim()).filter(topic => topic);
    }

    // 处理图片选择
    handleImageSelection() {
        const files = $('#postImages')[0].files;
        if (files.length > 9) {
            utils.showMessage('最多只能上传9张图片', 'warning');
            $('#postImages').val('');
            return;
        }
        
        this.updateImagePreview(files, 'imagePreview');
    }
    
    // 处理修改时的图片选择
    handleUpdateImageSelection() {
        const files = $('#updateImages')[0].files;
        if (files.length > 9) {
            utils.showMessage('最多只能上传9张图片', 'warning');
            $('#updateImages').val('');
            return;
        }
        
        this.updateImagePreview(files, 'updateImagePreview');
    }

    // 处理视频选择
    handleVideoSelection() {
        const file = $('#postVideo')[0].files[0];
        if (file && !file.type.startsWith('video/')) {
            utils.showMessage('请选择视频文件', 'warning');
            $('#postVideo').val('');
            return;
        }
        
        this.updateVideoPreview(file, 'videoPreview');
    }
    
    // 处理修改时的视频选择
    handleUpdateVideoSelection() {
        const file = $('#updateVideo')[0].files[0];
        if (file && !file.type.startsWith('video/')) {
            utils.showMessage('请选择视频文件', 'warning');
            $('#updateVideo').val('');
            return;
        }
        
        this.updateVideoPreview(file, 'updateVideoPreview');
    }

    // 处理话题输入
    handleTopicInput(e) {
        if (e.key === 'Enter' || e.key === ',') {
            e.preventDefault();
            const input = $('#postTopics');
            const value = input.val().trim();
            if (value) {
                // 可以添加话题标签显示逻辑
            }
        }
    }
    
    // 处理修改时的话题输入
    handleUpdateTopicInput(e) {
        if (e.key === 'Enter' || e.key === ',') {
            e.preventDefault();
            const input = $('#updateTopics');
            const value = input.val().trim();
            if (value) {
                // 可以添加话题标签显示逻辑
            }
        }
    }

    // 处理审核动态
    async handleReviewPost(e) {
        const postId = $(e.currentTarget).data('id');
        
        utils.confirmDialog('确定要通过审核并发布此动态吗？', async () => {
            try {
                const response = await utils.apiRequest('/api/web/post/review/', {
                    method: 'POST',
                    body: JSON.stringify({
                        post_id: postId,
                        status: 'approved'
                    })
                });

                if (response.code === 200) {
                    utils.showMessage('动态审核通过', 'success');
                    this.loadPostList();
                } else {
                    utils.showMessage(response.error_msg || '审核失败', 'danger');
                }
            } catch (error) {
                utils.showMessage('网络错误，请重试', 'danger');
            }
        });
    }

    // 处理编辑动态
    async handleEditPost(e) {
        const postId = $(e.currentTarget).data('id');
        
        try {
            const response = await utils.apiRequest(`/api/web/post/detail/${postId}/`);
            
            if (response.code === 200) {
                this.fillUpdateForm(response.data.post);
            } else {
                utils.showMessage(response.error_msg || '获取动态详情失败', 'danger');
            }
        } catch (error) {
            utils.showMessage('网络错误，请重试', 'danger');
        }
    }
    
    // 填充修改表单
    fillUpdateForm(post) {
        $('#updatePostId').val(post.id);
        $('#updateContent').val(post.content);
        $('#updateTopics').val(post.topics.map(t => `#${t}`).join(', '));
        
        // 显示现有图片
        this.displayExistingImages(post.images);
        
        // 显示现有视频
        this.displayExistingVideo(post.video_url);
    }
    
    // 显示现有图片
    displayExistingImages(images) {
        const container = $('#existingImages');
        container.empty();
        
        if (images && images.length > 0) {
            images.forEach((image, index) => {
                container.append(`
                    <div class="d-inline-block position-relative me-2 mb-2">
                        <img src="${image}" class="img-thumbnail" style="width: 100px; height: 100px; object-fit: cover;">
                        <button type="button" class="btn btn-sm btn-danger position-absolute top-0 end-0 p-1 delete-existing-image" data-index="${index}">
                            <i class="fas fa-times"></i>
                        </button>
                    </div>
                `);
            });
            
            // 绑定删除现有图片事件
            $('.delete-existing-image').click((e) => this.handleDeleteExistingImage(e));
        } else {
            container.html('<p class="text-muted">暂无图片</p>');
        }
    }
    
    // 显示现有视频
    displayExistingVideo(videoUrl) {
        const container = $('#existingVideo');
        container.empty();
        
        if (videoUrl) {
            container.append(`
                <div class="position-relative">
                    <video controls class="rounded" style="max-width: 200px;">
                        <source src="${videoUrl}">
                    </video>
                    <button type="button" class="btn btn-sm btn-danger position-absolute top-0 end-0 p-1 delete-existing-video">
                        <i class="fas fa-times"></i>
                    </button>
                </div>
            `);
            
            // 绑定删除现有视频事件
            $('.delete-existing-video').click(() => this.handleDeleteExistingVideo());
        } else {
            container.html('<p class="text-muted">暂无视频</p>');
        }
    }
    
    // 处理删除现有图片
    handleDeleteExistingImage(e) {
        const index = $(e.currentTarget).data('index');
        $(e.currentTarget).closest('.d-inline-block').remove();
        
        // 可以在这里添加隐藏字段来标记要删除的图片
    }
    
    // 处理删除现有视频
    handleDeleteExistingVideo() {
        $('#existingVideo').html('<p class="text-muted">暂无视频</p>');
        
        // 可以在这里添加隐藏字段来标记要删除的视频
    }
    
    // 处理修改动态
    async handleUpdatePost(e) {
        e.preventDefault();
        
        const postId = $('#updatePostId').val();
        const content = $('#updateContent').val().trim();
        const topicsText = $('#updateTopics').val().trim();
        const topics = topicsText.split(',').map(topic => topic.trim().replace('#', '')).filter(topic => topic);
        
        if (!content) {
            utils.showMessage('请输入动态内容', 'warning');
            return;
        }
        
        if (content.length > 100) {
            utils.showMessage('动态内容不能超过100个字', 'warning');
            return;
        }

        const formData = new FormData();
        formData.append('post_id', postId);
        formData.append('content', content);
        formData.append('topics', JSON.stringify(topics));
        
        // 添加新图片
        const imageFiles = $('#updateImages')[0].files;
        for (let i = 0; i < imageFiles.length; i++) {
            formData.append('images', imageFiles[i]);
        }
        
        // 添加新视频
        const videoFile = $('#updateVideo')[0].files[0];
        if (videoFile) {
            formData.append('video', videoFile);
        }

        const submitBtn = $('#updatePostForm button[type="submit"]');
        utils.setLoading(submitBtn, true, '保存中...');

        try {
            const response = await utils.apiRequest('/api/web/post/update/', {
                method: 'POST',
                body: formData
            });

            if (response && response.code === 200) {
                utils.showMessage('动态修改成功', 'success');
                $('#updatePostModal').modal('hide');
                this.resetUpdateForm();
                this.loadPostList();
            } else {
                utils.showMessage(response.error_msg || '修改失败', 'danger');
            }
        } catch (error) {
            utils.showMessage(error.message || '网络错误，请重试', 'danger');
        } finally {
            utils.setLoading(submitBtn, false);
        }
    }
    
    // 处理删除动态
    async handleDeletePost(e) {
        const postId = $(e.currentTarget).data('id');
        
        utils.confirmDialog('确定要删除这条动态吗？此操作不可恢复。', async () => {
            try {
                const response = await utils.apiRequest('/api/web/post/delete/', {
                    method: 'POST',
                    body: JSON.stringify({ post_id: postId })
                });

                if (response.code === 200) {
                    utils.showMessage('动态删除成功', 'success');
                    this.loadPostList();
                } else {
                    utils.showMessage(response.error_msg || '删除失败', 'danger');
                }
            } catch (error) {
                utils.showMessage('网络错误，请重试', 'danger');
            }
        });
    }

    // 处理查看留言
    handleViewComments(e) {
        const postId = $(e.currentTarget).data('id');
        // 实现查看留言逻辑
        utils.showMessage('留言查看功能开发中...', 'info');
    }

    // 设置图片上传
    setupImageUpload() {
        // 可以添加拖拽上传等功能
    }

    // 更新图片预览
    updateImagePreview(files, containerId) {
        const preview = $(`#${containerId}`);
        preview.empty();
        
        Array.from(files).forEach(file => {
            const reader = new FileReader();
            reader.onload = function(e) {
                preview.append(`
                    <img src="${e.target.result}" class="img-thumbnail me-2 mb-2" 
                         style="width: 80px; height: 80px; object-fit: cover;">
                `);
            };
            reader.readAsDataURL(file);
        });
    }

    // 更新视频预览
    updateVideoPreview(file, containerId) {
        const preview = $(`#${containerId}`);
        preview.empty();
        
        if (file) {
            const reader = new FileReader();
            reader.onload = function(e) {
                preview.html(`
                    <video controls class="rounded" style="max-width: 200px;">
                        <source src="${e.target.result}" type="${file.type}">
                    </video>
                `);
            };
            reader.readAsDataURL(file);
        }
    }

    // 重置创建表单
    resetCreateForm() {
        $('#createPostForm')[0].reset();
        $('#imagePreview').empty();
        $('#videoPreview').empty();
    }
    
    // 重置修改表单
    resetUpdateForm() {
        $('#updatePostForm')[0].reset();
        $('#existingImages').empty();
        $('#existingVideo').empty();
        $('#updateImagePreview').empty();
        $('#updateVideoPreview').empty();
    }

    // 显示加载状态
    showLoading() {
        $('#postList').html(`
            <div class="text-center py-4">
                <div class="loading"></div>
                <p class="mt-2">加载中...</p >
            </div>
        `);
    }
}

// 图片模态框功能
function openImageModal(imageUrl) {
    $('#imageModal img').attr('src', imageUrl);
}

// 全局PostManagement实例
let postManagement;

// 页面加载完成后初始化
$(document).ready(function() {
    // 初始化PostManagement类
    postManagement = new PostManagement();
});