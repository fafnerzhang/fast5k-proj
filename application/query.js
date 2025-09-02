var query ={
	init:function(){
		var self =this;
		self.vm = new Vue({
			el:'#app',
			data:{
                msg:",,,,",
				list :[],//活動主題列表數據
				listgroup:[],//組別數據
                active:{activeTheme:"222"},//活動文本數據
                indexadvertise:[],
				county:[],//國家數據
				iphone:[],//手機數據
				web:[],//web數據
				Browse:[],//瀏覽數據
				loginName:sessionStorage.getItem("AdminLoginUserName"),
				queryRegistInfo:{id:"2",groupModel:{groupName:""}}
			},
			methods:{
				setKeyWorld:function(str){
					var templ = "";
					if(query.vm==undefined)
					return;
					this.listgroup = query.vm.listgroup;
					for(var i =0;i<this.listgroup.length;i++){
						templ+="<tr class=\"second-bg\"><td>"+this.listgroup[i].groupName+"</td><td>"+this.listgroup[i].place+"</td><td>"+this.listgroup[i].number+"</td><td>"+this.listgroup[i].remark+"</td></tr>";
					}
						return str.replace("{{groupbyContent}}",templ);
				},
				callRegisterBtn:function(id){
						var index = layer.load(1, {
							shade: [0.2,'#fff'] //0.1透明度的白色背景
						});
					ajaxGet(sendEmail, {RegisterId:id,GmailType:"Other"}, function success(data){
						layer.close(index);
						if(data.success==true){
							//$(".success").removeClass("dsn");
							alert("發送成功，請查收郵件信息");
				        	$("#callRegisterBtn").hide();
				        }else{
							alert(data.message);
						}
					}, function error(data) {})
				}
			},
			computed:{
				GetAddress:function(){
				return (this.queryRegistInfo.city+"-"+this.queryRegistInfo.district+"-"+this.queryRegistInfo.address);
				}
			},
			filters:{
				formatDate:function (val) {
					var value=new Date(val);
					//var value=val.substr(0,10)
					var year=value.getFullYear();
					var month=padDate(value.getMonth()+1);
					var day=padDate(value.getDate());
					var hour=padDate(value.getHours());
					var minutes=padDate(value.getMinutes());
					var seconds=padDate(value.getSeconds());
					// return year+'-'+month+'-'+day+' '+hour+':'+minutes+':'+seconds;
					return year+'-'+month+'-'+day;
				},
				formatDate2:function(val){
					if(val==undefined || val==null || val==""){
						return val;
					}
					if(val.length>=10){
						return val.substring(0,10);
					}
					return val;
				}
			} 
		});
	}
}
query.init();
