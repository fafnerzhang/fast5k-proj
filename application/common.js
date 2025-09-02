// var IPHTTP = "http://localhost:5009/api";//suSan
var IPHTTP = "https://twrunnerapi.soonnet.org/api"; //测试地址

var ACTIVEPAGE = IPHTTP+"/areas/Active/GetActive";//首頁接口
var ADVERTISE = IPHTTP+"/areas/Advertise";//獲取活動圖片
var CHECKREGISTER = IPHTTP+"/areas/register/checkregister";//身份查重
var GETGROUP = IPHTTP+"/areas/group/getgroup";//活動小組獲取
var UPDATATEGROUP =IPHTTP+"/areas/Register/UpdateGroupId";//更換小組
var REGISTERUSER = IPHTTP+"/areas/register/registeruser";//報名提交接口
var REGISTERSCHEDULE = IPHTTP+"/areas/Register/Registerschedule";//查询进度
var UPDATEREG = IPHTTP+"/areas/Register/UpdateRegister";//修改报名信息
var CONFIRMREGISTER = IPHTTP+"/areas/register/confirmregister";//郵件確認接口
var getAuthInfo = IPHTTP+"/areas/userinfo/getuserinfo";
var sendEmail = IPHTTP+"/areas/sendemail/sendemail";
if(GetUrlParan("SuccessFul")!="success"){
if(sessionStorage.getItem("activeId")==undefined || sessionStorage.getItem("activeId")==null){
	if(location.href.indexOf("index.html")<=0){
		location.href="../index.html"
	}
}
}
 

// console.log(location.href);
var hr = location.href;
// if(window.screen.width < 500 && window.screen.height < 900){
	
// }else{
	
// }

Swager();

window.addEventListener('resize', function(){ this.Swager(); }, false);
function Swager(){
	if(isMobile()!=null){
		if(hr.indexOf("road_phone")<0){
			if(hr.indexOf("/road_run/html/")>0){
				hr = hr.replace("/road_run/html/","/road_phone/html/");
			}
			if(hr.indexOf("/road_run/")>0){
			hr=	hr.replace("/road_run/","/road_phone/");
			}
			window.location.href=hr;
		}
	}else{
		if(hr.indexOf("road_run")<0){
			if(hr.indexOf("/road_phone/html/")>0){
				hr = hr.replace("/road_phone/html/","/road_run/html/");
			}
			if(hr.indexOf("/road_phone/")>0){
			hr=	hr.replace("/road_phone/","/road_run/");
			}
			window.location.href=hr;
		}
	}
}
//判斷手機端還是pc端
function isMobile() {
        var userAgentInfo = navigator.userAgent;
		// var mobileAgents = [ "Android", "iPhone", "SymbianOS", "Windows Phone", "iPad","iPod"];
		var screen_width = window.screen.width;
        var screen_height = window.screen.height;   
        var mobiletype = '';
 		 //根据userAgent判断是否是手机
        // for (var v = 0; v < mobileAgents.length; v++) {
        //    if (userAgentInfo.indexOf(mobileAgents[v]) > 0 ) {
			   		if(screen_width < 1000){
			        // console.log(mobiletype = mobileAgents[v]);
					// return mobiletype = mobileAgents[v];
					return true;
		        }
            // } 
        // }
 }
 IsIE();
function IsIE(){
	try{
		if (window.ActiveXObject || "ActiveXObject" in window)
		{
			alert("本站點對IE兼容性不友好，建議採用其他瀏覽器嘗試報名，或PC站點報名");
		}else{
			console.log("not ie");
		}
	}catch(err){
		console.log("驗證IE方式出錯了");
	}
}

function PCWEB(){
	var agent = navigator.userAgent;
	var bInfo="";
	if(agent.indexOf('MSIE')>= 0){bInfo="IE";}
	if(agent.indexOf('Firefox')>= 0) {bInfo="Mozilla Firefox";}
	if(agent.indexOf('Safari')>= 0) {bInfo="Apple Safari";}
	if(agent.indexOf('Chrome')>= 0) {bInfo="Chrome";}
	if(agent.indexOf('Netscape')>= 0) {bInfo="Opera";}
	return bInfo;
}

function btnDisplay(btnn,defaultVal,val){
		var count = 60;
		var countdown = setInterval(CountDown, 1000);
		function CountDown() {
			$(btnn).attr("disabled", true);
			$(btnn).text("Please wait " + count + " seconds!");
			$(btnn).css({'background-color':'gray'});
			if (count == 0) {
				$(btnn).text(defaultVal).removeAttr("disabled");
				$(btnn).css({'background-color':'#c4363c'});
				clearInterval(countdown);
			}
			count--;
		}
}

function ajaxPost(url,data,callback){
	$.ajax({
		url:url,
		data:data,
		type:'post',
		dataType:'json',
		crossDomain: true,
		contentype:'application/json',
		success:function(response){
			if(response == null || response == '') {
				console.log("server null");
			} else {
				// console.log("server<<<<<<<<<<<<<" + JSON.stringify(response));
				callback(response);
			}
		},
		error:function(xhr){
			ajaxErrors(xhr)
		}
	});
}
function ajaxGet(url,data,callback){
	$.ajax({
		url:url,
		data:data,
		type:'get',
		dataType:'json',
		crossDomain: true,
		contentype:'application/json',
		success:function(response){
			if(response == null || response == '') {
				console.log("server null");
			} else {
				// console.log("server<<<<<<<<<<<<<" + JSON.stringify(response));
				callback(response);
			}
		},
		error:function(xhr){
			ajaxErrors(xhr)
		}
	});
}
function ajaxErrors(xhr) {
	var errorStr = "";
	
	if(xhr.readyState == 4 && xhr.status == 0) {
		errorStr = "!!!!!!!服务器连接异常，请稍候再试";
	} else if(xhr.readyState == 0 && xhr.status == 0) {
		//timeout
	errorStr = "!!!!!服务器连接超时，请稍候再试";
	} else if(xhr.readyState == 4 && xhr.status == 500) {
		//服务器错误
	errorStr = "!!!!!服务器错误500";
	} else if(xhr.readyState == 4 && xhr.status == 404) {
		errorStr = "资源未找到：404";
	} else {
		//errorStr = "网络连接异常，请稍候再试";
		errorStr = "!!!!!网络异常:" + xhr.readyState + "  " + xhr.status;
		}
		alert(errorStr);
		return errorStr;
};

function GetUrlParan(paraName){
	　var url = document.location.toString();
　　　　var arrObj = url.split("?");

　　　　if (arrObj.length > 1) {
　　　　　　var arrPara = arrObj[1].split("&");
　　　　　　var arr;

　　　　　　for (var i = 0; i < arrPara.length; i++) {
　　　　　　　　arr = arrPara[i].split("=");

　　　　　　　　if (arr != null && arr[0] == paraName) {
　　　　　　　　　　return arr[1];
　　　　　　　　}
　　　　　　}
　　　　　　return "";
　　　　}
　　　　else {
　　　　　　return "";
　　　　}
}

function padDate(va){
	va=va<10?'0'+va:va;
	return va
}

function setCookie(cname, cvalue, exdays) {
    var d = new Date();
    d.setTime(d.getTime() + (exdays*24*60*60*1000));
    var expires = "expires="+ d.toUTCString();
    document.cookie = cname + "=" + cvalue + ";" + expires + ";path=/";
} 

function getCookie(cname) {
    var name = cname + "=";
    var decodedCookie = decodeURIComponent(document.cookie);
    var ca = decodedCookie.split(';');
    for(var i = 0; i <ca.length; i++) {
        var c = ca[i];
        while (c.charAt(0) == ' ') {
            c = c.substring(1);
         }
         if (c.indexOf(name) == 0) {
            return c.substring(name.length, c.length);
         }
     }
    return "";
} 