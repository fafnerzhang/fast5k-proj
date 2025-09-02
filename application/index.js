//tab點擊事件
var home={
	init:function(){
		var self =this;
		self.bindtap();
		this.SplitLocation();
		self.data();
	},
	bindtap:function(){
		var self  = this;
		//tab點擊事件
		$(".pagetap").on("click",function(){
			$(this).parents("li").addClass("current").siblings("li").removeClass("current");
		});
		
	},
	//獲取其他頁面點擊tab
	SplitLocation:function(){
		var locations = location.href;
		var allurl = locations.split("#");
		if(allurl[1]=="activery"){
			$(".navigation ul li").eq(1).addClass("current").siblings("li").removeClass("current");
		}else if(allurl[1]=="attention"){
			$(".navigation ul li").eq(2).addClass("current").siblings("li").removeClass("current");
		}
	},
	data:function(){
		var self = this;
		var prame = {IsMobile:0};
		ajaxGet(ACTIVEPAGE, prame, function success(data){
			if(data.success) {
				if(data.data.active==null){
					alert("暫無開啟的活動");
					sessionStorage.setItem("activeId","");
					return;
				}
				// console.log(data.data.active);
				query.vm.active = data.data.active;
				query.vm.listgroup = data.data.group;
				query.vm.indexadvertise = data.data.advertise;
				var activeId = data.data.active.id;
				var status = data.data.active.status;
				sessionStorage.setItem("activeId",activeId);
				setCookie("activeId",activeId,0);
        		self.Getimage(activeId,status);
			}else{
				alert(data.message);
			}
		}, function error(data) {})

	},
	//獲取活動圖片
	Getimage:function(activeId,status){
		var self = this;
		var prame = {activeId: activeId,status: status,isMobile: 0};
		ajaxPost(ADVERTISE, prame, function success(data){
			if(data.success) {
	        		var imglist = data.data;
			}else{
				alert(data.message);
			}
		}, function error(data) {})
	}
}
home.init();
