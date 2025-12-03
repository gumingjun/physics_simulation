# GitHub提交作业详细步骤

## 一、安装Git

1. 访问Git官网：https://git-scm.com/downloads
2. 下载适合Windows系统的Git安装包
3. 双击安装，按照默认选项一路下一步即可
4. 安装完成后，在开始菜单找到"Git Bash"并打开

## 二、配置Git

在Git Bash中执行以下命令，设置你的Git身份信息：

```bash
git config --global user.name "你的GitHub用户名"
git config --global user.email "你的GitHub注册邮箱"
```

## 三、创建GitHub仓库

1. 登录GitHub账号：https://github.com
2. 点击右上角的"+"号，选择"New repository"
3. 填写仓库信息：
   - Repository name: 输入仓库名称（建议使用physics_simulation）
   - Description: 输入简短描述（可选）
   - 选择仓库可见性：Public（公开）或Private（私有）
   - 不要勾选"Initialize this repository with a README"
   - 点击"Create repository"
4. 创建成功后，复制仓库的HTTPS或SSH地址（HTTPS地址格式：https://github.com/用户名/仓库名.git）

## 四、初始化本地Git仓库并推送代码

1. 在Git Bash中，导航到你的项目目录：
   ```bash
   cd d:/trae/physics_simulation
   ```

2. 初始化Git仓库：
   ```bash
   git init
   ```

3. 将项目文件添加到暂存区：
   ```bash
   git add .
   ```

4. 提交代码到本地仓库：
   ```bash
   git commit -m "Initial commit"
   ```

5. 关联远程GitHub仓库：
   ```bash
   git remote add origin https://github.com/你的用户名/你的仓库名.git
   ```

6. 推送代码到GitHub：
   ```bash
   git push -u origin master
   ```
   （如果提示需要输入GitHub账号密码，输入你的GitHub用户名和密码即可；如果使用SSH则需要配置SSH密钥）

## 五、验证提交

1. 回到GitHub仓库页面，刷新页面
2. 你应该能看到你的项目文件已经成功上传

## 六、提交作业

将你的GitHub仓库链接（格式：https://github.com/用户名/仓库名）提交给老师即可。

## 注意事项

1. 如果推送时遇到"fatal: 'origin' does not appear to be a git repository"错误，请检查远程仓库地址是否正确
2. 如果遇到权限问题，可以尝试使用HTTPS地址而非SSH地址
3. 如果你已经有了.gitignore文件，Git会自动忽略其中指定的文件
4. 建议定期提交代码，保持良好的版本控制习惯
