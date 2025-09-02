var check = {
  init: function () {
    var self = this
    //頁面渲染
    var parame = JSON.parse(sessionStorage.getItem('parame'))
    for (var i = 0; i < parame.length; i++) {
      $('.table_right input').eq(i).val(parame[i])
    }
    self.bindtap()
  },
  bindtap: function () {
    var self = this
    //上一步點擊事件
    $('.back').on('click', function () {
      window.history.back()
    })
    //發出提交按鈕
    $('.right').on('click', function () {
      self.SendData()
    })
  },
  SendData: function () {
    try {
      let SEXMODEL = +sessionStorage.getItem('SEXMODEL')
      if (SEXMODEL == 2 && sessionStorage.getItem('sextype') != 'man') {
        alert('此組別僅限男性報名，請返回上一步重新選擇')
        return
      }
      if (SEXMODEL == 1 && sessionStorage.getItem('sextype') != 'female') {
        alert('此組別僅限女性報名，請返回上一步重新選擇')
        return
      }
      var index = layer.load(1, {
        shade: [0.3, '#fff'], //0.1透明度的白色背景
      })

      var self = this

      var webtype = PCWEB() //浏览器类型

      //var IP = returnCitySN.cip;
      var IP = 'none'

      var parame = {
        Name: $('.name').val(),
        Sex: sessionStorage.getItem('sextype'),
        BirthDay: $('.birthday').val(),
        CertificateType: sessionStorage.getItem('papertype'),
        CertificateNo: $('.cardnum').val(),
        Tel: $('.telphone').val(),
        Mobile: $('.mobile').val(),
        City: sessionStorage.getItem('urdata'),
        District: sessionStorage.getItem('town'),
        Address: sessionStorage.getItem('village'),
        Email: $('.email').val(),
        Country: IP,
        SportType: sessionStorage.getItem('sport'),
        Channel: sessionStorage.getItem('chanel'),
        EmergencyContact: $('.spectialname').val(),
        EmergencyTel: $('.specialmobile').val(),
        EmergencyRelationship: $('.specilaship').val(),
        GroupId: sessionStorage.getItem('groupid'),
        ActiveId: sessionStorage.getItem('activeId'),
        FromTo: webtype,
      }

      ajaxPost(
        REGISTERUSER,
        parame,
        function success(data) {
          layer.close(index)
          if (data.success) {
            window.location.href = 'sucess.html?registerId=' + data.data.id
          } else {
            if (data.message == undefined) {
              alert(data.message)
            } else {
              alert(data.message)
            }
          }
        },
        function error(data) {
          alert('請求服務器失敗，請檢查網絡信息')
        }
      )
    } catch (err) {
      alert('提交失敗，請刷新頁面後再提交')
    }
  },
}
check.init()
