import { app } from "../../scripts/app.js";

// ====================== Dreamina Seedance 节点增强 ======================
app.registerExtension({
    name: "ComfyUI.Dreamina.Seedance",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData.name !== "DreaminaSeedanceTextToVideo") return;

        // 节点创建后的初始化
        const onNodeCreated = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            if (onNodeCreated) {
                onNodeCreated.apply(this, arguments);
            }

            // 美化 Prompt 输入框
            const promptWidget = this.widgets.find(w => w.name === "prompt");
            if (promptWidget) {
                promptWidget.inputEl.style.height = "140px";
                promptWidget.inputEl.style.fontSize = "14px";
                promptWidget.inputEl.style.lineHeight = "1.5";
            }

            // 美化 Negative Prompt
            const negWidget = this.widgets.find(w => w.name === "negative_prompt");
            if (negWidget) {
                negWidget.inputEl.style.height = "80px";
            }

            // 添加节点标题颜色
            this.title = "🌊 Dreamina Seedance 2.0";
            this.bgcolor = "#1a3a5f";
            this.color = "#0f2439";
        };

        // 右键菜单增强
        const getExtraMenuOptions = nodeType.prototype.getExtraMenuOptions;
        nodeType.prototype.getExtraMenuOptions = function (_, options) {
            if (getExtraMenuOptions) {
                getExtraMenuOptions.call(this, _, options);
            }

            options.push({
                content: "📖 查看中文帮助文档",
                callback: () => {
                    window.open("/dreamina/docs/zh", "_blank");
                }
            });

            options.push({
                content: "📖 View English Documentation",
                callback: () => {
                    window.open("/dreamina/docs/en", "_blank");
                }
            });

            options.push({
                content: "🔄 重置为默认参数",
                callback: () => {
                    this.widgets.forEach(widget => {
                        if (widget.name === "duration") widget.value = 5;
                        if (widget.name === "poll_interval") widget.value = 2.0;
                        if (widget.name === "max_wait_time") widget.value = 300;
                        if (widget.name === "use_env_url") widget.value = true;
                    });
                    this.setDirtyCanvas(true);
                }
            });
        };

        // 执行时显示提示
        const onExecuted = nodeType.prototype.onExecuted;
        nodeType.prototype.onExecuted = function (message) {
            if (onExecuted) {
                onExecuted.apply(this, arguments);
            }

            if (message?.status && message.status[0]) {
                const status = message.status[0];
                if (status.includes("失败") || status.includes("Error")) {
                    this.title = "❌ Dreamina Seedance";
                } else if (status.includes("完成")) {
                    this.title = "✅ Dreamina Seedance";
                }
            }
        };
    }
});

// 注册静态资源路由提示（可选）
console.log("🌊 Dreamina Seedance 2.0 Web Extension Loaded");