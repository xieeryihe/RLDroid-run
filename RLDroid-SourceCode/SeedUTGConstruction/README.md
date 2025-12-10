运行指南：
### 1.环境
首先需要配置mvn环境，参考
https://blog.csdn.net/A_4201314/article/details/131783024
写得非常详细。

### 2.jar包依赖
基本上需要的包我都上传了。

下面是我的下载来源。

soot相关的依赖jar包需要自己安装，详情查看：
https://blog.csdn.net/qq_35481726/article/details/127849174

其中 sootclasses-trunk-jar-with-dependencies.jar 版本没有找到，问ai说，这是主干版本，一般可以用别的版本替代，比如 soot-4.2.1-jar-with-dependencies。
我看上面csdn那篇博客都有这个文件，但是他刚好没说这个文件是从哪里来的。

https://github.com/softwaresecured/soot
这个似乎是fork的仓库里，有提到
> The "sootclasses-trunk-jar-with-dependencies.jar" file is an all-in-one file that also contains all the required libraries.

但是给的链接都失效了。

apktool 相关的查看
https://bitbucket.org/iBotPeaches/apktool/downloads/

运行之后发现还缺一个 android.jar
我传的 libs 中的 android.jar是 Android SDK 的29版本中的。
目录类似：D:\AndroidSDK\platforms\android-29

### 3.运行配置
需要配置一下 src/main/resources/config.properties
其中有数据库的相关内容，问ai说数据库的内容是为了存分析结果，可以暂时不用。
但是apk路径要配置，不然不知道解析哪个。

另一个python分析，我丢给ai，它说不需要任何输入，看到这个输出的seed UTG和哪个runtime的UTG没有关系。

