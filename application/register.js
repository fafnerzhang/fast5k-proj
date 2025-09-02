var register = {
  init: function () {
    var self = this
    self.data()
    self.bindtap()
    self.dataactive()
    self.GroupSelectChange()
    self.Duplicate = true
    if (
      sessionStorage.getItem('activeId') == null ||
      sessionStorage.getItem('activeId') == '' ||
      sessionStorage.getItem('activeId') == undefined
    ) {
      location.href = '/road_run/index.html'
      return
    }
    //if(document.cookie.indexOf("Yisitant")<0 && document.cookie.indexOf("iUser")<0){//sessionStorage.getItem("AuthUser")==null
    //alert("請登錄尋寶網，再進行報名");
    // location.href="https://210.21.243.82:8046/Home/Index?ClientId=2827e130cc3f49749dd86bdeea48ef6a";
    //location.href="https://soonnet.org?loginCBK="+location.href;
    //return;
    //}
  },
  GroupSelectChange: function () {
    $('.group.groupselect').on('change', function () {

      let groupItem = query.vm.listgroup.filter((item) => {
        return (item.groupId ==$('.table_right .group').find('option:selected').attr('data-id'))
      });
      $(".table_right input[name='sextype']").prop('disabled', false);
      // console.log($(".table_right input[name='sextype']"))
      if (groupItem.length == 0) return;

     if (groupItem[0].sex == 1) {
       $(".table_right input[name='sextype']").eq(0).prop('checked', false)
       $(".table_right input[name='sextype'][value='男/Male']").prop(
         'disabled',
         true
       )
     }

     if (groupItem[0].sex == 2) {
       $(".table_right input[name='sextype']").eq(1).prop('checked', false)
       $(".table_right input[name='sextype'][value='女/Female']").prop(
         'disabled',
         true
       )
     }
      sessionStorage.setItem('SEXMODEL',groupItem[0].sex);
    })
  },
  //点击上一步加载数据
  BACKLoad: function () {
    var parame = JSON.parse(sessionStorage.getItem('parame'))
    if (parame != null) {
      for (var i = 0; i < parame.length; i++) {
        //獲取組別值
        if (i == 0) {
          $('.table_right .group').val(parame[i])
        } else if (i == 1) {
          $('.table_right .name').val(parame[i])
        } else if (i == 2) {
          if (parame[i] == '男/Male') {
            $(".table_right input[name='sextype']").eq(0).attr('checked', true)
          } else {
            $(".table_right input[name='sextype']").eq(1).attr('checked', true)
          }
        } else if (i == 3) {
          var arry = parame[i].split('-')
          if (arry != null && arry != undefined && arry.length >= 3) {
            $('.table_right .select').eq(0).val(arry[0])
            $('.table_right .select').eq(1).val(arry[1])
            $('.table_right .select').eq(2).val(arry[2])
          }
        } else if (i == 4) {
          if (parame[i] == '身份證') {
            $(".table_right input[name='papertype']")
              .eq(0)
              .attr('checked', true)
          } else {
            $(".table_right input[name='papertype']")
              .eq(1)
              .attr('checked', true)
          }
        } else if (i == 5) {
          $('.table_right .numbers').val(parame[i])
        } else if (i == 6) {
          $('.table_right .mobilenum').val(parame[i])
        } else if (i == 7) {
          $('.table_right .telNum').val(parame[i])
        } else if (i == 8) {
          var arry = parame[i].split('-')
          if (arry != null && arry != undefined && arry.length >= 3) {
            $('.table_right .address')
              .eq(0)
              .children('option:selected')
              .text(arry[0])
            $('.table_right .address')
              .eq(1)
              .children('option:selected')
              .text(arry[1])
            $('.table_right .village').val(arry[2])
          }
        } else if (i == 9) {
          $('.table_right .email').val(parame[i])
        } else if (i == 10) {
          $('.table_right .sport').eq(0).val(parame[i])
        } else if (i == 11) {
          $('.table_right .contionpath').eq(0).val(parame[i])
        } else if (i == 12) {
          $('.table_right .specialname').val(parame[i])
        } else if (i == 13) {
          $('.table_right .specialtel').val(parame[i])
        } else if (i == 14) {
          $('.table_right .specialship').val(parame[i])
        }
      }
    }
  },
  dataactive: function () {
    var self = this
    var prame = { IsMobile: 0 }
    ajaxGet(
      ACTIVEPAGE,
      prame,
      function success(data) {
        if (data.success) {
          if (data.data.active == null) {
            alert('暫無開啟的活動')
            sessionStorage.setItem('activeId', '')
            location.href = '/road_run/index.html'
            return
          }
          //   console.log(data.data.active);
          if (data.data.active.signUpStatus == 'stop') {
            if (
              data.data.active.alertTitle !== null &&
              data.data.active.alertTitle !== '' &&
              data.data.active.alertTitle !== undefined
            ) {
              alert(data.data.active.alertTitle)
            } else {
              alert('當前活動不允許報名，請關注等待開啟')
            }
            sessionStorage.setItem('activeId', '')
            location.href = '/road_run/index.html'
          }
          if (!data.data.isOpen) {
            alert('當前活動不允許報名，請關注等待開啟')
            sessionStorage.setItem('activeId', '')
            location.href = '/road_run/index.html'
          }
          query.vm.active = data.data.active
          query.vm.listgroup = data.data.group
          query.vm.indexadvertise = data.data.advertise
          var activeId = data.data.active.id
          //	var status = data.data.active.status;
          sessionStorage.setItem('activeId', activeId)
          //	self.Getimage(activeId,status);
          register.BACKLoad()
        } else {
          alert(data.message)
        }
      },
      function error(data) {}
    )
  },

  bindtap: function () {
    var self = this
    //下一步點擊事件
    $('.footer_button button').on('click', function () {
      //判斷是否都有mask
      for (var i = 0; i < $('.table_right .message').length; i++) {
        if (!$('.table_right .message').eq(i).hasClass('mask')) {
          $('.table_right .message').addClass('mask')
        }
      }
      if (!$('.btn_select .message').hasClass('mask')) {
        $('.btn_select .message').addClass('mask')
      }
      //獲取組別值
      var classtype = $('.table_right .group').eq(0).val()
      //獲取姓名
      var name = $('.table_right .name').val()
      //獲取性別
      var sextype = $(".table_right input[name='sextype']:checked").attr(
        'sextype'
      )
      var sex = $(".table_right input[name='sextype']:checked").val()
      //獲取出生日期
      var birthyear = $('.table_right .select').eq(0).val()
      var birthmonth = $('.table_right .select').eq(1).val()
      var birthday = $('.table_right .select').eq(2).val()
      var birthtime = birthyear + '-' + birthmonth + '-' + birthday
      var now = new Date(query.vm.active.activeTime)
      var nowYear = now.getFullYear()
      var nowMonth = now.getMonth() + 1
      var nowDay = now.getDate()
      var yearDiff = nowYear - birthyear
      console.log(
        query.vm.active.activeTime + '=' + nowMonth + '-' + birthmonth
      )
      if (yearDiff < 10) {
        //失败提示，未满18岁 return false;
        alert('10歲以下不得報名')
        console.log(1)
        return
      } else if (yearDiff == 10) {
        if (nowMonth - birthmonth < 0) {
          //失败提示，未满18岁 return false;
          alert('10歲以下不得報名')
          console.log(nowMonth - birthmonth)
          return
        } else if (nowMonth - birthmonth == 0) {
          if (nowDay - birthday < 0) {
            //失败提示，未满18岁 return false;
            alert('10歲以下不得報名')
            console.log(3)
            return
          }
        }
      } else {
        console.log(4)
      }
      //獲取證件類型
      var papertype = $(".table_right input[name='papertype']:checked").attr(
        'papertype'
      )
      var papers = $(".table_right input[name='papertype']:checked").val()
      //獲取證件編碼
      var papernumber = $('.table_right .numbers').val()
      if (papers != '其它有效證件') {
        var checkIdentity = register.checkIdCard(papernumber)
        if (checkIdentity == false) {
          return
        }
      }

      //獲取聯繫電話
      var mobileNum = $('.table_right .mobilenum').val()
      //獲取市話
      var telNum = $('.table_right .telNum').val()
      //獲取通訊地址
      var urban = $('.table_right .address')
        .eq(0)
        .children('option:selected')
        .text()
      var town = $('.table_right .address')
        .eq(1)
        .children('option:selected')
        .text()
      if (urban == '請選擇縣市' || town == '請選擇鄉鎮市區') {
        alert('請選擇正確的通訊地址')
        return
      }
      var village = $('.table_right .village').val()
      var address = urban + '-' + town + '-' + village
      //獲取電子郵箱
      var email = $('.table_right .email').val()
      var email2 = $('.table_right .email2').val()
      //獲取運動種類
      var sporttype = '其他' // $(".table_right .sport").eq(0).val();
      var sport = 'other' // $(".table_right .sport").eq(0).children("option:selected").attr("type");
      //獲取信息渠道
      var contionpath = $('.table_right .contionpath').eq(0).val()
      var chanel = $('.table_right .contionpath')
        .eq(0)
        .children('option:selected')
        .attr('type')
      //獲取參加次數
      var Participation = $('.table_right .num').val()
      //獲取緊急人姓名
      var specialname = $('.table_right .specialname').val()
      //獲取緊急人電話
      var specialtel = $('.table_right .specialtel').val()
      //關係
      var specialship = $('.table_right .specialship').val()
      //獲取是否同意書
      var agrement = $('.btn_select input').is(':checked')
      if (email2 != email) {
        alert('兩次郵箱輸入不正確')
        return
      }
      //參數數組
      var parame = [
        classtype,
        name,
        sex,
        papers,
        papernumber,
        mobileNum,
        email,
        email2,
        sporttype,
        contionpath,
        specialname,
        specialtel,
        specialship,
      ]
      var daytime = [birthyear, birthmonth, birthday]
      var Communication = [urban, town, village]
      //緩存數組傳值
      var data = [
        classtype,
        name,
        sex,
        birthtime,
        papers,
        papernumber,
        mobileNum,
        telNum,
        address,
        email,
        sporttype,
        contionpath,
        specialname,
        specialtel,
        specialship,
      ]
      data = JSON.stringify(data)
      sessionStorage.setItem('urdata', urban)
      sessionStorage.setItem('town', town)
      sessionStorage.setItem('village', village)
      sessionStorage.setItem('parame', data)
      sessionStorage.setItem('sextype', sextype)
      sessionStorage.setItem('papertype', papertype)
      sessionStorage.setItem('papernumber', papernumber)
      sessionStorage.setItem('email', email)
      sessionStorage.setItem('sport', sport)
      sessionStorage.setItem('chanel', chanel)
      var index = layer.load(1, {
        shade: [0.2, '#fff'], //0.1透明度的白色背景
      })
      ajaxPost(
        CHECKREGISTER,
        {
          CertificateType: papertype,
          CertificateNo: papernumber,
          Email: email,
          ActiveId: sessionStorage.getItem('activeId'),
        },
        function success(data) {
          layer.close(index)
          if (data.success == true) {
            self.Verification(parame, daytime, Communication, agrement)
          } else {
            alert(data.message)
            self.Duplicate = false
          }
        },
        function error(data) {}
      )

      //获取活动id
      groupid = $('.table_right .group').find('option:selected').attr('data-id')
      sessionStorage.setItem('groupid', groupid)
    })
    //身份證查重
    $('.idcard input').blur(function () {
      var idnum = $('.idcard input').val()

      var papers = $(".table_right input[name='papertype']:checked").val()
      if (papers == '' || papers == null || papers == undefined) {
        alert('請輸入證件類型！')
        return
      }
      if (papers != '其它有效證件') {
        var checkID = register.checkIdCard(idnum)
        if (checkID == false) {
          return
        }
      }

      var papervalue = $(".table_right input[name='papertype']:checked").attr(
        'papertype'
      )
      self.IdCard(papervalue, idnum)
    })
    //验证邮箱
    $('.table_right .email2').blur(function () {
      var email = $('.table_right .email').val()
      var email2 = $('.table_right .email2').val()
      if (email2 != email) {
        alert('兩次郵箱輸入不正確')
        return
      }
    })
    //電子郵箱驗證
    //  $(".email").blur(function () {
    //  	var email = $(this).val();
    //  	var patrn = /^[\w-]+@[\w-]+(\.[\w-]+)+$/;
    //  	if (!patrn.test(email)) {
    //  		$(this).siblings(".message").removeClass("mask");
    //  		$(this).val('');
    //  	} else {
    //  		if (!$(this).siblings(".message").hasClass("dsn")) {
    //  			$(this).siblings(".message").addClass("mask");
    //  		}
    //  	}
    //  });
  },
  //組別數據獲取
  data: function () {
    var self = this
    var prames = {
      activeId: sessionStorage.getItem('activeId'),
    }
    ajaxPost(
      GETGROUP,
      prames,
      function success(data) {
        if (data.success == true) {
          var strhtml = ''
          var data = data.data
          for (var i = 0; i < data.length; i++) {
            if (data[i].status == 'Full') {
              strhtml =
                strhtml +
                '<option disabled = "disabled" value=' +
                data[i].groupName +
                ' data-id=' +
                data[i].groupId +
                '>【已滿】' +
                data[i].groupName +
                '</option>'
            } else {
              strhtml =
                strhtml +
                '<option value=' +
                data[i].groupName +
                ' data-id=' +
                data[i].groupId +
                '>' +
                data[i].groupName +
                '</option>'
            }
          }
          strhtml =
            '<option selected="selected" value="">請選擇組別</option>' + strhtml
          $('.group').html(strhtml)
        } else {
          alert(data.message)
        }
      },
      function error(data) {}
    )
  },
  IdCard: function (papers, idnum) {
    var self = this
    var prame = {
      CertificateType: papers,
      CertificateNo: idnum,
      ActiveId: sessionStorage.getItem('activeId'),
    }
    ajaxPost(
      CHECKREGISTER,
      prame,
      function success(data) {
        if (data.success == true) {
          self.Duplicate = true
        } else {
          alert(data.message)
          self.Duplicate = false
        }
      },
      function error(data) {}
    )
  },
  Verification: function (parame, daytime, Communication, agrement) {
    var self = this
    var paramelist = parame
    var time = daytime
    var address = Communication
    var Whether = false
    for (var i = 0; i < paramelist.length; i++) {
      if (
        paramelist[i] == '' ||
        paramelist[i] == null ||
        paramelist[i] == undefined
      ) {
        $('.table_text').eq(i).children('.message').removeClass('mask')
        Whether = true
      }
    }
    for (var j = 0; j < time.length; j++) {
      if (time[j] == '0') {
        $('.table_right').eq(3).children('.message').removeClass('mask')
        Whether = true
      }
    }
    for (var z = 0; z < address.length; z++) {
      if (
        address[z] == '0' ||
        address[z] == '' ||
        address[z] == null ||
        address[z] == undefined
      ) {
        $('.table_right').eq(8).children('.message').removeClass('mask')
        Whether = true
      }
    }
    if (agrement == false) {
      $('.btn_select .message').removeClass('mask')
      Whether = true
      return
    }
    if (Whether == true) {
      alert('頁面信息填寫有誤，請確認再提交')
    }
    //跳轉頁面
    if (Whether == false) {
      window.location.href = 'check_data.html'
    }
  },
  /**js实现：

* 國民身分證統一編號：共有十位，第一位為英文字母，以後九位為數字
* L1 D1 D2 D3 D4 D5 D6 D7 D8 D9
* 計算方法：
* a. 字母L1由表(二)中，找到其代號兩位，令其為X1、X2。X1為十位，X2為個位。
* b. 計算方法：
* Y=X1 + 9 * X2 +8 * D1+7 * D2+6 * D3+5 * D4+4 * D5 + 3 * D6 + 2 * D7 + D8 +D9
* 如：M120675371 合法真实的身份证号
* 表(二)
* 序號 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26
* 字母 A B C D E F G H J K L M N P Q R S T U V X Y W Z I O
* 代號 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35
*
*/
  checkIdCard: function (idNo) {
    if (idNo == null || idNo == '') {
      alert('請輸入台灣身份證號')
      return false
    }
    if (idNo.length != 10) {
      alert('國民身分證統一編號長度不正確(10)')
      return false
    }
    var eng = idNo.substring(0, 1)
    var num = idNo.substring(1, 10)
    var sex = idNo.substring(1, 2)
    eng = eng.toUpperCase()
    var regNum = /^[0-9]+.?[0-9]*/ //判断字符串是否为数字//判断正整数/[1−9]+[0−9]∗]∗/;//判断字符串是否为数字//判断正整数/[1−9]+[0−9]∗]∗/
    var regEng = /^[A-Za-z]+$/
    if (!regNum.test(num)) {
      alert('國民身分證統一編號不正確')
      return false
    }
    if (sex != 1 && sex != 2) {
      alert('國民身分證統一編號不正確')
      return false
    }
    if (!regEng.test(eng)) {
      alert('國民身分證統一編號不正確')
      return false
    }
    //var key=[‘A’,’B’,’C’,’D’,’E’,’F’,’G’,’H’,’J’,’K’,’L’,’M’,’N’,’P’,’Q’,’R’,’S’,’T’,’U’,’V’,’X’,’Y’,’W’,’Z’,’I’,’O’];
    var key = 'ABCDEFGHJKLMNPQRSTUVXYWZIO'
    var value = [
      '10',
      '11',
      '12',
      '13',
      '14',
      '15',
      '16',
      '17',
      '18',
      '19',
      '20',
      '21',
      '22',
      '23',
      '24',
      '25',
      '26',
      '27',
      '28',
      '29',
      '30',
      '31',
      '32',
      '33',
      '34',
      '35',
    ]
    var pos = key.indexOf(eng)
    if (pos == -1) {
      alert('國民身分證統一編號不正確')
      return false
    }
    var x1 = value[pos].substring(0, 1)
    var x2 = value[pos].substring(1, 2)
    var y =
      parseInt(x1) +
      9 * parseInt(x2) +
      8 * parseInt(num.substring(0, 1)) +
      7 * parseInt(num.substring(1, 2)) +
      6 * parseInt(num.substring(2, 3)) +
      5 * parseInt(num.substring(3, 4)) +
      4 * parseInt(num.substring(4, 5)) +
      3 * parseInt(num.substring(5, 6)) +
      2 * parseInt(num.substring(6, 7)) +
      parseInt(num.substring(7, 8))
    var checkResult = y % 10
    if (10 - checkResult == num.substring(8, 9)) {
      return true
    } else {
      if (checkResult == 0 && num.substring(8, 9) == 0) {
        //若取余之后的结果为0，那么末尾的数为0

        return true
      } else {
        alert('國民身分證統一編號不正確')
        return false
      }
    }
  },
}
register.init();
