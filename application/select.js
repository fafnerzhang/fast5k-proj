var selects = {
	init:function(){
		var self = this;
		self.Year();
		self.months();
		self.day();
		self.urbanDistrict();
		self.TownShip();
		self.querys();
		self.callbackBtn();
		self.UpdateRegisterBtn();
	},
	Year:function(){
		var self = this ;
		var yeartime = "1940";
		var date = new Date;
        var year = date.getFullYear(); 
        var strhtml = '';
		for(var i=year;i>=yeartime;i--){
			strhtml = strhtml +'<option value='+i+'>'+i+'</option>';
		}
		strhtml = '<option selected="selected" value="0">西元</option>' + strhtml;
		$(".table_right .select").eq(0).html(strhtml);
	},
	months:function(){
		var self = this;
		var strhtml = '';
		for(var i=1;i<=12;i++){
			strhtml = strhtml +'<option value='+i+'>'+i+'</option>';
		}
		strhtml = '<option selected="selected" value="0">月</option>' + strhtml;
		$(".table_right .select").eq(1).html(strhtml);
	},
	day:function(){
		var self = this;
		var strhtml = '';
		for(var i=1;i<=31;i++){
			strhtml = strhtml +'<option value='+i+'>'+i+'</option>';
		}
		strhtml = '<option selected="selected" value="0">日</option>' + strhtml;
		$(".table_right .select").eq(2).html(strhtml);
	},
	urbanDistrict:function(){
		var self  =  this;
		var city = ['台北市','新北市','桃園市','台中市','台南市','高雄市','基隆市','新竹市','嘉義市','新竹縣','苗栗縣','彰化縣','南投縣','雲林縣','嘉義縣','屏東縣','宜蘭縣','花蓮縣','臺東縣','澎湖縣','金門縣','連江縣','國外'];
		var strhtml = '';
		for(var i=0;i<city.length;i++){
			strhtml = strhtml +'<option value='+i+'>'+city[i]+'</option>';
	    }
		strhtml = '<option selected="selected" value="">請選擇縣市</option>' + strhtml;
		$(".table_right .address").eq(0).html(strhtml);
	},	
	TownShip:function(){
		var self = this;
		//台北市
		var city1 = ['中正區','大同區','中山區','松山區','大安區','萬華區','信義區','士林區','北投區','內湖區','南港區','文山區'];
		//新北市
		var city2 = ['萬里區','板橋區','新莊區','中和區','永和區','土城區','樹林區','三峽區','鶯歌區','三重區','蘆洲區','五股區','泰山區','林口區','八里區','淡水區','三芝區','石門區','金山區','汐止區','瑞芳區','貢寮區','平溪區','雙溪區','新店區','深坑區','石碇區','坪林區','烏來區'];
		//桃園市
		var city3 = ['桃園區','中壢區','平鎮區','八德區','楊梅區','蘆竹區','大溪區','龍潭區','龜山區','大園區','觀音區','新屋區','復興區'];
		//台中市
		var city4 = ['中區','東區','南區','西區','北區','北屯區','西屯區','南屯區','太平區','大里區','霧峰區','烏日區','豐原區','后里區','石岡區','東勢區','新社區','潭子區','大雅區','神岡區','大肚區','沙鹿區','龍井區','梧棲區','清水區','大甲區','外埔區','大安區','和平區'];
		//台南市
		var city5 = ['東區','南區','北區','安平區','安南區','永康區','歸仁區','新化區','左鎮區','玉井區','楠西區','南化區','仁德區','關廟區','龍崎區','官田區','麻豆區','佳里區','西港區','七股區','將軍區','學甲區','北門區','新營區','後壁區','白河區','東山區','六甲區','下營區','柳營區','鹽水區','善化區','大內區','山上區','新市區','安定區'];
		//高雄市
		var city6 = ['楠梓區','左營區','鼓山區','三民區','鹽埕區','前金區','新興區','苓雅區','前鎮區','旗津區','小港區','鳳山區','大寮區','鳥松區','林園區','仁武區','大樹區','大社區','岡山區','路竹區','橋頭區','梓官區','彌陀區','永安區','燕巢區','田寮區','阿蓮區','茄萣區','湖內區','旗山區','美濃區','內門區','杉林區','甲仙區','六龜區','茂林區','桃源區','那瑪夏區'];
		//基隆市
		var city7 = ['仁愛區','中正區','信義區','中山區','安樂區','暖暖區','七堵區'];
		//新竹市
		var city8 = ['東區','北區','香山區'];
		//嘉義市
		var city9 = ['東區','西區'];
		//新竹縣
		var city10 = ['竹北市','竹東鎮','新埔鎮','關西鎮','湖口鄉','新豐鄉','峨眉鄉','寶山鄉','北埔鄉','芎林鄉','橫山鄉','尖石鄉','五峰鄉'];
		//苗栗縣
		var city11 = ['苗栗市','頭份市','竹南鎮','後龍鎮','通霄鎮','苑裡鎮','卓蘭鎮','造橋鄉','西湖鄉','頭屋鄉','公館鄉','銅鑼鄉','三義鄉','大湖鄉','獅潭鄉','三灣鄉','南庄鄉','泰安鄉'];
		//彰化縣
		var city12 = ['彰化市','員林市','和美鎮','鹿港鎮','溪湖鎮','二林鎮','田中鎮','北斗鎮','花壇鄉','芬園鄉','大村鄉','永靖鄉','伸港鄉','線西鄉','福興鄉','秀水鄉','埔心鄉','埔鹽鄉','大城鄉','芳苑鄉','竹塘鄉','社頭鄉','二水鄉','田尾鄉','埤頭鄉','溪州鄉'];
		//南投縣
		var city13 = ['南投市','埔里鎮','草屯鎮','竹山鎮','集集鎮','名間鄉','鹿谷鄉','中寮鄉','魚池鄉','國姓鄉','水里鄉','信義鄉','仁愛鄉'];
		//雲林縣
		var city14 = ['斗六市','斗南鎮','虎尾鎮','西螺鎮','土庫鎮','北港鎮','林內鄉','古坑鄉','大埤鄉','莿桐鄉','褒忠鄉','二崙鄉','崙背鄉','麥寮鄉','臺西鄉','東勢鄉','元長鄉','四湖鄉','口湖鄉','水林鄉'];
		//嘉義縣
		var city15 = ['太保市','朴子市','布袋鎮','大林鎮','民雄鄉','溪口鄉','新港鄉','六腳鄉','東石鄉','義竹鄉','鹿草鄉','水上鄉','中埔鄉','竹崎鄉','梅山鄉','番路鄉','大埔鄉','阿里山鄉'];
		//屏東縣
		var city16 = ['屏東市','潮州鎮','東港鎮','恆春鎮','萬丹鄉','長治鄉','麟洛鄉','九如鄉','里港鄉','鹽埔鄉','高樹鄉','萬巒鄉','內埔鄉','竹田鄉','新埤鄉','枋寮鄉','新園鄉','崁頂鄉','林邊鄉','南州鄉','佳冬鄉','琉球鄉','車城鄉','滿州鄉','枋山鄉','霧臺鄉','瑪家鄉','泰武鄉','來義鄉','春日鄉','獅子鄉','牡丹鄉','三地門鄉'];
		//宜蘭縣
		var city17 = ['宜蘭市','頭城鎮','羅東鎮','蘇澳鎮','礁溪鄉','壯圍鄉','員山鄉','冬山鄉','五結鄉','三星鄉','大同鄉','南澳鄉'];
		//花蓮縣
		var city18 = ['花蓮市','鳳林鎮','玉里鎮','新城鄉','吉安鄉','壽豐鄉','光復鄉','豐濱鄉','瑞穗鄉','富里鄉','秀林鄉','萬榮鄉','卓溪鄉'];
		//臺東縣
		var city19 = ['臺東市','成功鎮','關山鎮','長濱鄉','池上鄉','東河鄉','鹿野鄉','卑南鄉','大武鄉','綠島鄉','太麻里鄉','海端鄉','延平鄉','金峰鄉','達仁鄉','蘭嶼鄉'];
		//澎湖縣
		var city20 = ['馬公市','湖西鄉','白沙鄉','西嶼鄉','望安鄉','七美鄉'];
		//金門縣
		var city21 = ['金城鎮','金湖鎮','金沙鎮','金寧鄉','烈嶼鄉','烏坵鄉'];
		//連江縣
		var city22 = ['南竿鄉','北竿鄉','莒光鄉','東引鄉'];
		//國外
		var city23 = ['亞洲','歐洲','美洲','大洋洲','非洲'];
		var city = [city1,city2,city3,city4,city5,city6,city7,city8,city9,city10,city11,city12,city13,city14,city15,city16,city17,city18,city19,city20,city21,city22,city23];
		$(".table_right .address").eq(0).bind("change",function(){
			var gcitynum = parseInt($(".table_right .address").eq(0) .val());
			var strhtml = '';
			for(var j=0;j<city.length;j++){
				if(gcitynum==j){
					var citynum = city[j];
					for(var i=0;i<citynum.length;i++){
						strhtml = strhtml +'<option value='+i+'>'+citynum[i]+'</option>';
					}
				}
			}
			strhtml = '<option selected="selected" value="">請選擇鄉鎮市區</option>' + strhtml;
		    $(".table_right .address").eq(1).html(strhtml);
		});
	},
	querys:function(){
		$(".content button").on("click",function(){
			for(var i=0;i<$(".LokCommonButton").length;i++){
				if(!$(".LokCommonButton").eq(i).hasClass('dsn')){
					$(".LokCommonButton").eq(i).addClass("dsn");
				}
			}
			var idnum = $("#RUNNER_HKID").val().trim(); //身份證
			var email = $("#RUNNER_Email").val().trim(); //電子郵箱
			if(!idnum){
				$("#RequiredFieldValidator1").removeClass("dsn");
				return;
			} 
			// var patrn = /^[\w-]+@[\w-]+(\.[\w-]+)+$/;
			// if(!email){
			// 	$("#RequiredFieldValidator2").removeClass("dsn");
			// 	return;
			// }else if(!patrn.test(email)){
			// 	$("#RegularExpressionValidator1").removeClass("dsn");
			// 	return;
			// }
			var index = layer.load(1, {
				shade: [0.2,'#fff'] //0.1透明度的白色背景
			});
			//數據查詢
			var prame = {Email:email,CertificateNo:idnum,ActiveId:sessionStorage.getItem("activeId"),CertificateType:sessionStorage.getItem("papertype")}; 
			ajaxPost(REGISTERSCHEDULE, prame, function success(data){
				layer.close(index);
				if(data.success==true){
					$("#callRegisterBtn").show();
						if(data.data.listData!=null){
							var d = data.data.listData[0];
							query.vm.queryRegistInfo = d;
							$("#groupSelect").val(query.vm.queryRegistInfo.groupModel.groupId);
							if(query.vm.queryRegistInfo.status=="successful"){
								$("#groupSelect").attr("disabled",true);
								$("#updateGroupBtn").remove();
							}
							$(".table_list").removeClass("dsn");
							$(".contiont").addClass("dsn");

							// sessionStorage.setItem("parame",[

							// ])
							// location.href="/road_run/html/check_data.html";
						}
			 }else{
					alert(data.message);
				}
			}, function error(data) {})
		   });
	},
	callbackBtn:function(){
		$(".callback a").on("click",function(){
			$(".table_list").addClass("dsn");
			$(".contiont").removeClass("dsn");
		});
	},
	UpdateRegisterBtn:function(){
		$("#updateregBtn").on("click",function(){
			var idType = $("#certificateType").val(); //身份證类型
			var idnum = $("#certificateNo").val(); //身份證
			if(idType!="其它有效證件"){
				var checkId=selects.checkIdCard(idnum);
				if(checkId==false){
					return;
				}
			}
			var email = $("#emaliData").val(); //郵箱
			if (email == "" || email == null) {
				alert("請輸入郵箱");
				return;
			}
			if (!selects.checkEmail(email)) {
				alert("請輸入正確郵箱");
				return;
			}
			var Rid = $("#Rid").val(); //报名id
			var prame = { Id: Rid, CertificateNo: idnum, Email: email }; 
			var index = layer.load(1, {
				shade: [0.2,'#fff'] //0.1透明度的白色背景
			  });
			ajaxPost(UPDATEREG, prame, function success(data){
				layer.close(index);
				if(data.success==true){
							$(".table_list").addClass("dsn");
							$(".contiont").removeClass("dsn");
					
			 }else{
					alert(data.message);
				}
			}, function error(data) {

			});
		});
		$("#updateemailBtn").on("click", function () {
			var idType = $("#certificateType").val(); //身份證类型
			var idnum = $("#certificateNo").val(); //身份證
			if (idType != "其它有效證件") {
				var checkId = selects.checkIdCard(idnum);
				if (checkId == false) {
					return;
				}
			}
			var email = $("#emaliData").val(); //郵箱
			if (email == "" || email == null) {
				alert("請輸入郵箱");
				return;
			}
			if (!selects.checkEmail(email)) {
				alert("請輸入正確郵箱");
				return;
			}
			var Rid = $("#Rid").val(); //报名id
			var prame = { Id: Rid, CertificateNo: idnum, Email: email };
			var index = layer.load(1, {
				shade: [0.2, '#fff'] //0.1透明度的白色背景
			});
			ajaxPost(UPDATEREG, prame, function success(data) {
				layer.close(index);
				if (data.success == true) {
					$(".table_list").addClass("dsn");
					$(".contiont").removeClass("dsn");

				} else {
					alert(data.message);
				}
			}, function error(data) {

			});
		});

		$("#updateGroupBtn").on("click",function(){
			var groupSelect = $("#groupSelect").val(); //报名分组ID
			var Rid = $("#Rid").val(); //报名id
			var index = layer.load(1, {
				shade: [0.2,'#fff'] //0.1透明度的白色背景
			  });
			  var prame = {Id:Rid,GroupId:groupSelect};
			  ajaxPost(UPDATATEGROUP, prame, function success(data){
				layer.close(index);
				  if(data.success) {
						  layer.msg("修改成功");
					  //	callbackUrl(2);
				  }else{
					  alert(data.message);
				  }
			  }, function error(data) {})
		});
	},
	
	checkIdCard:function(idNo){
		if(idNo==null||idNo==""){alert("請輸入台灣身份證號");return false;}
		if(idNo.length!=10){alert("國民身分證統一編號長度不正確(10)");return false;}
		var eng=idNo.substring(0,1);
		var num=idNo.substring(1,10);
		var sex=idNo.substring(1,2);
		eng=eng.toUpperCase();
		var regNum = /^[0-9]+.?[0-9]*/;//判断字符串是否为数字//判断正整数/[1−9]+[0−9]∗]∗/;//判断字符串是否为数字//判断正整数/[1−9]+[0−9]∗]∗/
		var regEng=/^[A-Za-z]+$/;
		if (!regNum.test(num)){alert("國民身分證統一編號不正確");return false;}
		if(sex!=1&&sex!=2){alert("國民身分證統一編號不正確");return false; }
		if (!regEng.test(eng)){alert("國民身分證統一編號不正確");return false;}
		//var key=[‘A’,’B’,’C’,’D’,’E’,’F’,’G’,’H’,’J’,’K’,’L’,’M’,’N’,’P’,’Q’,’R’,’S’,’T’,’U’,’V’,’X’,’Y’,’W’,’Z’,’I’,’O’];
		var key="ABCDEFGHJKLMNPQRSTUVXYWZIO";
		var value=['10','11','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26','27','28','29','30','31','32','33','34','35'];
		var pos=key.indexOf(eng);
		if(pos==-1){alert("國民身分證統一編號不正確");return false;}
		var x1=value[pos].substring(0,1);
		var x2=value[pos].substring(1,2);
		var y=parseInt(x1)+9*parseInt(x2) +8*parseInt(num.substring(0,1))+7*parseInt(num.substring(1,2))+
		6*parseInt(num.substring(2,3))+5*parseInt(num.substring(3,4))+
		4*parseInt(num.substring(4,5)) + 3*parseInt(num.substring(5,6))+
		2*parseInt(num.substring(6,7)) + parseInt(num.substring(7,8));
		var checkResult = y%10;
		if((10-checkResult)==num.substring(8,9)){
		
		return true;
		}else{
		if(checkResult==0&&num.substring(8,9)==0){
		//若取余之后的结果为0，那么末尾的数为0
		
		return true;
		}else{
		alert("國民身分證統一編號不正確");
		return false;
		}
		}
		},
	checkEmail:function (str) {
		var reg = /^([a-zA-Z0-9_-])+@([a-zA-Z0-9_-])+((\.[a-zA-Z0-9_-]{2,3}){1,2})$/;
		return reg.test(str);
		}
};
selects.init();
