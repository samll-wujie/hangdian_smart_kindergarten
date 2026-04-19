// 食谱管理功能
class FoodManagement {
    constructor() {
        this.currentDate = new Date();
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadTodayFood();
        this.setupDatePicker();
    }

    bindEvents() {
        // 发布食谱表单提交
        $('#publishFoodForm').submit((e) => this.handlePublishFood(e));
        
        // 日期选择
        $('#foodDate').change(() => this.loadFoodByDate());
    }

    // 设置日期选择器
    setupDatePicker() {
        $('#foodDate').val(utils.formatDate(this.currentDate));
    }

    // 加载今日食谱
    async loadTodayFood() {
        this.showLoading();
        
        try {
            const response = await utils.apiRequest('/api/web/food/get/');
            
            if (response.code === 200) {
                this.displayFoodData(response.data);
            } else {
                this.displayEmptyFood();
            }
        } catch (error) {
            this.displayEmptyFood();
        }
    }

    // 按日期加载食谱
    async loadFoodByDate() {
        const date = $('#foodDate').val();
        if (!date) return;
        
        this.showLoading();

        try {
            const response = await utils.apiRequest(`/api/web/food/get/?date=${date}`);
            
            if (response.code === 200) {
                this.displayFoodData(response.data);
            } else {
                this.displayEmptyFood();
            }
        } catch (error) {
            this.displayEmptyFood();
        }
    }

    // 显示食谱数据
    displayFoodData(foodData) {
        const container = $('#foodContainer');
        
        if (!foodData || !foodData.food_data) {
            this.displayEmptyFood();
            return;
        }
        
        const food = foodData.food_data;
        const imageUrl = foodData.image_url;
        
        container.html(`
            <div class="row">
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h5 class="card-title mb-0">今日食谱详情</h5>
                        </div>
                        <div class="card-body">
                            <div class="meal-section mb-3">
                                <h6><i class="fas fa-sun text-warning me-2"></i>早餐</h6>
                                <p class="meal-content">${food.breakfast || '未设置'}</p >
                            </div>
                            
                            <div class="meal-section mb-3">
                                <h6><i class="fas fa-sun text-orange me-2"></i>午餐</h6>
                                <p class="meal-content">${food.lunch || '未设置'}</p >
                            </div>
                            
                            <div class="meal-section">
                                <h6><i class="fas fa-moon text-primary me-2"></i>晚餐</h6>
                                <p class="meal-content">${food.dinner || '未设置'}</p >
                            </div>

                            <div class="mt-3 text-muted small">
                                <i class="fas fa-clock me-1"></i>
                                发布时间: ${utils.formatDate(foodData.publish_time, 'MM-DD HH:mm')}
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h5 class="card-title mb-0">食谱图片</h5>
                        </div>
                        <div class="card-body text-center">
                            ${imageUrl ? `
                                < img src="${imageUrl}" class="img-fluid rounded shadow" 
                                     style="max-height: 400px;" alt="今日食谱">
                                <div class="mt-3">
                                    <button class="btn btn-success" onclick="downloadImage('${imageUrl}')">
                                        <i class="fas fa-download me-1"></i>下载图片
                                    </button>
                                </div>
                            ` : `
                                <div class="text-muted py-5">
                                    <i class="fas fa-utensils fa-3x mb-3"></i>
                                    <p>暂无食谱图片</p >
                                </div>
                            `}
                        </div>
                    </div>
                </div>
            </div>

            <div class="mt-3">
                <button class="btn btn-outline-primary" onclick="editFood()">
                    <i class="fas fa-edit me-1"></i>修改食谱
                </button>
                <button class="btn btn-outline-danger ms-2" onclick="deleteFood()">
                    <i class="fas fa-trash me-1"></i>删除食谱
                </button>
            </div>
        `);
    }

    // 显示空食谱状态
    displayEmptyFood() {
        $('#foodContainer').html(`
            <div class="text-center py-5 text-muted">
                <i class="fas fa-utensils fa-3x mb-3"></i>
                <h5>今日暂无食谱</h5>
                <p class="mb-4">请发布今日的食谱信息</p >
                <button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#publishFoodModal">
                    <i class="fas fa-plus me-1"></i>发布今日食谱
                </button>
            </div>
        `);
    }

    // 处理发布食谱
    async handlePublishFood(e) {
        e.preventDefault();
        
        const breakfast = $('#breakfast').val().trim();
        const lunch = $('#lunch').val().trim();
        const dinner = $('#dinner').val().trim();
        
        if (!breakfast && !lunch && !dinner) {
            utils.showMessage('请至少填写一餐的食谱内容', 'warning');
            return;
        }

        const foodData = {
            breakfast: breakfast,
            lunch: lunch,
            dinner: dinner
        };

        const submitBtn = $('#publishFoodForm button[type="submit"]');
        utils.setLoading(submitBtn, true, '发布中...');

        try {
            const response = await utils.apiRequest('/api/web/food/publish/', {
                method: 'POST',
                body: JSON.stringify({ food_data: foodData })
            });

            if (response.code === 200) {
                utils.showMessage('食谱发布成功', 'success');
                $('#publishFoodModal').modal('hide');
                this.loadTodayFood();
                $('#publishFoodForm')[0].reset();
            } else {
                utils.showMessage(response.error_msg || '发布失败', 'danger');
            }
        } catch (error) {
            utils.showMessage('网络错误，请重试', 'danger');
        } finally {
            utils.setLoading(submitBtn, false);
        }
    }

    // 显示加载状态
    showLoading() {
        $('#foodContainer').html(`
            <div class="text-center py-4">
                <div class="loading"></div>
                <p class="mt-2">加载中...</p >
            </div>
        `);
    }
}

// 下载图片功能
function downloadImage(imageUrl) {
    window.open(imageUrl, '_blank');
}

// 编辑食谱功能
function editFood() {
    // 实现编辑逻辑
    utils.showMessage('编辑功能开发中...', 'info');
}

// 删除食谱功能
async function deleteFood() {
    utils.confirmDialog('确定要删除今日食谱吗？', async () => {
        try {
            // 实现删除逻辑
            utils.showMessage('删除功能开发中...', 'info');
        } catch (error) {
            utils.showMessage('网络错误，请重试', 'danger');
        }
    });
}

// 页面加载完成后初始化
$(document).ready(function() {
    if ($('#foodContainer').length) {
        new FoodManagement();
    }
});