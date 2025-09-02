#!/usr/bin/env python3
"""
Taiwan Runner Registration Script
Replicates the functionality from index.js and register.js to get GroupId and ActiveId,
then post registration info to the API.
"""

import requests
import json
import re
import time
from datetime import datetime
from typing import Optional, Dict, Any, Tuple
import urllib.parse

# Import the request logger
from fast5k.utils import RequestLogger



class TaiwanRunnerRegistration:
    def __init__(self, enable_logging: bool = True):
        self.base_url = "https://twrunnerapi.soonnet.org/api"
        self.session = requests.Session()
        self.active_id = None
        self.group_id = None
        
        # Initialize request logger
        self.logger = RequestLogger() if enable_logging else None
        
        # Set default headers similar to the browser requests
        self.session.headers.update({
            "accept": "application/json, text/javascript, */*; q=0.01",
            "accept-language": "zh-TW,zh;q=0.9",
            "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
            "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
            "sec-ch-ua": '"Not=A?Brand";v="24", "Chromium";v="140"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"macOS"',
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-site"
        })

    def _log_request(self, method: str, url: str, payload: Any = None, 
                     response: Optional[requests.Response] = None, 
                     start_time: Optional[float] = None,
                     error_message: Optional[str] = None):
        """
        Log HTTP request and response details
        
        Args:
            method: HTTP method (GET, POST, etc.)
            url: Request URL  
            payload: Request payload/data
            response: Response object
            start_time: Request start time (from time.time())
            error_message: Error message if request failed
        """
        if not self.logger:
            return
            
        try:
            # Calculate duration
            duration_ms = None
            if start_time:
                duration_ms = int((time.time() - start_time) * 1000)
            
            # Extract response data
            status_code = None
            response_data = None
            success = None
            
            if response:
                status_code = response.status_code
                success = 200 <= status_code < 400
                
                try:
                    response_data = response.json()
                except Exception:
                    # If not JSON, store text content (truncated if too long)
                    response_data = response.text[:2000] if len(response.text) > 2000 else response.text
            else:
                success = False
            
            # Log the request
            self.logger.log_request(
                method=method,
                url=url,
                headers=dict(self.session.headers),
                payload=payload,
                status_code=status_code,
                response_data=response_data,
                duration_ms=duration_ms,
                success=success,
                error_message=error_message
            )
        except Exception as e:
            # Don't let logging errors break the main functionality
            print(f"Warning: Failed to log request: {e}")

    def get_active_info(self) -> Optional[Dict[Any, Any]]:
        """
        Get active event information - equivalent to home.data() in index.js
        """
        url = f"{self.base_url}/areas/Active/GetActive"
        params = {"IsMobile": 0}
        start_time = time.time()
        response = None
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            # Log successful request
            self._log_request("GET", url, params, response, start_time)
            
            data = response.json()
            if data.get("success"):
                if data["data"]["active"] is None:
                    print("暫無開啟的活動")
                    return None
                    
                self.active_id = data["data"]["active"]["id"]
                print(f"Active ID: {self.active_id}")
                print(f"Active Name: {data['data']['active'].get('activeName', 'N/A')}")
                print(f"Sign Up Status: {data['data']['active'].get('signUpStatus', 'N/A')}")
                
                return data["data"]
            else:
                print(f"Error getting active info: {data.get('message')}")
                return None
                
        except Exception as e:
            # Log failed request
            self._log_request("GET", url, params, response, start_time, str(e))
            print(f"Exception getting active info: {e}")
            return None

    def get_groups(self) -> Optional[Dict[Any, Any]]:
        """
        Get available groups for the active event - equivalent to register.data() in register.js
        """
        if not self.active_id:
            print("No active ID available")
            return None
        
        url = f"{self.base_url}/areas/group/getgroup"
        data = {"activeId": self.active_id}
        start_time = time.time()
        response = None
            
        try:
            response = self.session.post(url, data=data)
            response.raise_for_status()
            
            # Log successful request
            self._log_request("POST", url, data, response, start_time)
            
            result = response.json()
            if result.get("success"):
                groups = result["data"]
                print(f"Found {len(groups)} groups:")
                for i, group in enumerate(groups):
                    status_text = "【已滿】" if group["status"] == "Full" else ""
                    print(f"{i+1}. {status_text}{group['groupName']} (ID: {group['groupId']})")
                
                return groups
            else:
                print(f"Error getting groups: {result.get('message')}")
                return None
                
        except Exception as e:
            # Log failed request
            self._log_request("POST", url, data, response, start_time, str(e))
            print(f"Exception getting groups: {e}")
            return None

    def check_registration(self, certificate_type: str, certificate_no: str, email: str) -> bool:
        """
        Check if user is already registered - equivalent to CHECKREGISTER in register.js
        """
        if not self.active_id:
            print("No active ID available")
            return False
        
        url = f"{self.base_url}/areas/register/checkregister"
        data = {
            "CertificateType": certificate_type,
            "CertificateNo": certificate_no,
            "Email": email,
            "ActiveId": self.active_id
        }
        start_time = time.time()
        response = None
            
        try:
            response = self.session.post(url, data=data)
            response.raise_for_status()
            
            # Log successful request
            self._log_request("POST", url, data, response, start_time)
            
            result = response.json()
            if result.get("success"):
                print("Registration check passed")
                return True
            else:
                print(f"Registration check failed: {result.get('message')}")
                return False
                
        except Exception as e:
            # Log failed request
            self._log_request("POST", url, data, response, start_time, str(e))
            print(f"Exception checking registration: {e}")
            return False

    def register_user(self, registration_data: Dict[str, Any]) -> bool:
        """
        Register user - equivalent to posting to REGISTERUSER endpoint
        """
        if not self.active_id:
            print("No active ID available")
            return False
        
        url = f"{self.base_url}/areas/register/registeruser"
        
        # Prepare form data
        form_data = {
            "Name": registration_data["name"],
            "Sex": registration_data["sex"],
            "BirthDay": registration_data["birthday"],
            "CertificateType": registration_data["certificate_type"],
            "CertificateNo": registration_data["certificate_no"],
            "Tel": registration_data.get("tel", ""),
            "Mobile": registration_data["mobile"],
            "City": registration_data["city"],
            "District": registration_data["district"],
            "Address": registration_data["address"],
            "Email": registration_data["email"],
            "Country": registration_data.get("country", "none"),
            "SportType": registration_data.get("sport_type", "other"),
            "Channel": registration_data.get("channel", "other"),
            "EmergencyContact": registration_data["emergency_contact"],
            "EmergencyTel": registration_data["emergency_tel"],
            "EmergencyRelationship": registration_data["emergency_relationship"],
            "GroupId": registration_data["group_id"],
            "ActiveId": self.active_id,
            "FromTo": "Python"
        }
        
        start_time = time.time()
        response = None
            
        try:
            response = self.session.post(url, data=form_data)
            response.raise_for_status()
            
            # Log successful request
            self._log_request("POST", url, form_data, response, start_time)
            
            result = response.json()
            if result.get("success"):
                print("Registration successful!")
                print(f"Response: {json.dumps(result, ensure_ascii=False, indent=2)}")
                return True
            else:
                print(f"Registration failed: {result.get('message')}")
                print(f"Error code: {result.get('code')}")
                return False
                
        except Exception as e:
            # Log failed request
            self._log_request("POST", url, form_data, response, start_time, str(e))
            print(f"Exception during registration: {e}")
            return False

    def validate_taiwan_id(self, id_no: str) -> bool:
        """
        Validate Taiwan ID number - equivalent to checkIdCard in register.js
        """
        if not id_no or len(id_no) != 10:
            print("國民身分證統一編號長度不正確(10)")
            return False
            
        eng = id_no[0].upper()
        num = id_no[1:]
        sex = id_no[1]
        
        if not num.isdigit():
            print("國民身分證統一編號不正確")
            return False
            
        if sex not in ['1', '2']:
            print("國民身分證統一編號不正確")
            return False
            
        if not eng.isalpha():
            print("國民身分證統一編號不正確")
            return False
            
        # Taiwan ID validation algorithm
        key = 'ABCDEFGHJKLMNPQRSTUVXYWZIO'
        value = [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35]
        
        pos = key.find(eng)
        if pos == -1:
            print("國民身分證統一編號不正確")
            return False
            
        x1 = value[pos] // 10
        x2 = value[pos] % 10
        
        y = (x1 + 
             9 * x2 + 
             8 * int(num[0]) + 
             7 * int(num[1]) + 
             6 * int(num[2]) + 
             5 * int(num[3]) + 
             4 * int(num[4]) + 
             3 * int(num[5]) + 
             2 * int(num[6]) + 
             int(num[7]))
        
        check_result = y % 10
        expected = 10 - check_result if check_result != 0 else 0
        
        if expected == int(num[8]):
            return True
        else:
            print("國民身分證統一編號不正確")
            return False

    # Field validation functions based on register.js and select.js
    
    def validate_name(self, name: str) -> Tuple[bool, str]:
        """Validate name field"""
        if not name or name.strip() == "":
            return False, "請輸入姓名"
        if len(name.strip()) < 2:
            return False, "姓名長度至少2個字符"
        return True, ""
    
    def validate_sex(self, sex: str) -> Tuple[bool, str]:
        """Validate sex field"""
        valid_sexes = ["man", "woman", "男/Male", "女/Female"]
        if not sex or sex not in valid_sexes:
            return False, "請選擇性別"
        return True, ""
    
    def validate_birthday(self, birthday: str, active_time: str = None) -> Tuple[bool, str]:
        """Validate birthday and check age requirement (minimum 10 years old)"""
        if not birthday:
            return False, "請輸入出生日期"
        
        try:
            birth_date = datetime.strptime(birthday, "%Y-%m-%d")
        except ValueError:
            try:
                # Try alternative format
                birth_date = datetime.strptime(birthday, "%Y-%m-%d")
            except ValueError:
                return False, "出生日期格式不正確，請使用 YYYY-M-D 格式"
        
        # Use provided active_time or current date for age calculation
        if active_time:
            try:
                reference_date = datetime.strptime(active_time, "%Y-%m-%d")
            except ValueError:
                reference_date = datetime.now()
        else:
            reference_date = datetime.now()
        
        # Calculate age
        age = reference_date.year - birth_date.year
        if reference_date.month < birth_date.month or (
            reference_date.month == birth_date.month and reference_date.day < birth_date.day
        ):
            age -= 1
        
        if age < 10:
            return False, "10歲以下不得報名"
        
        return True, ""
    
    def validate_certificate_type(self, cert_type: str) -> Tuple[bool, str]:
        """Validate certificate type"""
        valid_types = ["identity", "other", "身份證", "其它有效證件"]
        if not cert_type or cert_type not in valid_types:
            return False, "請選擇證件類型"
        return True, ""
    
    def validate_certificate_no(self, cert_no: str, cert_type: str) -> Tuple[bool, str]:
        """Validate certificate number based on type"""
        if not cert_no or cert_no.strip() == "":
            return False, "請輸入證件號碼"
        
        # If it's Taiwan ID, validate using the algorithm
        if cert_type in ["identity", "身份證"]:
            if not self.validate_taiwan_id(cert_no):
                return False, "國民身分證統一編號不正確"
        
        return True, ""
    
    def validate_mobile(self, mobile: str) -> Tuple[bool, str]:
        """Validate mobile phone number"""
        if not mobile or mobile.strip() == "":
            return False, "請輸入手機號碼"
        
        # Remove spaces and hyphens
        mobile_clean = re.sub(r'[\s-]', '', mobile)
        
        # Taiwan mobile number pattern (starting with 09 and 10 digits total)
        if not re.match(r'^09\d{8}$', mobile_clean):
            return False, "請輸入正確的手機號碼格式 (09xxxxxxxx)"
        
        return True, ""
    
    def validate_tel(self, tel: str) -> Tuple[bool, str]:
        """Validate landline phone number (optional field)"""
        if not tel or tel.strip() == "":
            return True, ""  # Optional field
        
        # Remove spaces and hyphens
        tel_clean = re.sub(r'[\s-]', '', tel)
        
        # Taiwan landline pattern (area code + number, 8-10 digits total)
        if not re.match(r'^\d{8,10}$', tel_clean):
            return False, "請輸入正確的市話號碼格式"
        
        return True, ""
    
    def validate_address(self, city: str, district: str, address: str) -> Tuple[bool, str]:
        """Validate address components against Taiwan administrative divisions"""
        # Taiwan cities reference from application/select.js
        valid_cities = [
            '台北市', '新北市', '桃園市', '台中市', '台南市', '高雄市', '基隆市', 
            '新竹市', '嘉義市', '新竹縣', '苗栗縣', '彰化縣', '南投縣', '雲林縣', 
            '嘉義縣', '屏東縣', '宜蘭縣', '花蓮縣', '臺東縣', '澎湖縣', '金門縣', 
            '連江縣', '國外'
        ]
        
        # Taiwan districts reference from application/select.js - mapping by city index
        valid_districts_by_city = {
            0: ['中正區','大同區','中山區','松山區','大安區','萬華區','信義區','士林區','北投區','內湖區','南港區','文山區'],  # 台北市
            1: ['萬里區','板橋區','新莊區','中和區','永和區','土城區','樹林區','三峽區','鶯歌區','三重區','蘆洲區','五股區','泰山區','林口區','八里區','淡水區','三芝區','石門區','金山區','汐止區','瑞芳區','貢寮區','平溪區','雙溪區','新店區','深坑區','石碇區','坪林區','烏來區'],  # 新北市
            2: ['桃園區','中壢區','平鎮區','八德區','楊梅區','蘆竹區','大溪區','龍潭區','龜山區','大園區','觀音區','新屋區','復興區'],  # 桃園市
            3: ['中區','東區','南區','西區','北區','北屯區','西屯區','南屯區','太平區','大里區','霧峰區','烏日區','豐原區','后里區','石岡區','東勢區','新社區','潭子區','大雅區','神岡區','大肚區','沙鹿區','龍井區','梧棲區','清水區','大甲區','外埔區','大安區','和平區'],  # 台中市
            4: ['東區','南區','北區','安平區','安南區','永康區','歸仁區','新化區','左鎮區','玉井區','楠西區','南化區','仁德區','關廟區','龍崎區','官田區','麻豆區','佳里區','西港區','七股區','將軍區','學甲區','北門區','新營區','後壁區','白河區','東山區','六甲區','下營區','柳營區','鹽水區','善化區','大內區','山上區','新市區','安定區'],  # 台南市
            5: ['楠梓區','左營區','鼓山區','三民區','鹽埕區','前金區','新興區','苓雅區','前鎮區','旗津區','小港區','鳳山區','大寮區','鳥松區','林園區','仁武區','大樹區','大社區','岡山區','路竹區','橋頭區','梓官區','彌陀區','永安區','燕巢區','田寮區','阿蓮區','茄萣區','湖內區','旗山區','美濃區','內門區','杉林區','甲仙區','六龜區','茂林區','桃源區','那瑪夏區'],  # 高雄市
            6: ['仁愛區','中正區','信義區','中山區','安樂區','暖暖區','七堵區'],  # 基隆市
            7: ['東區','北區','香山區'],  # 新竹市
            8: ['東區','西區'],  # 嘉義市
            9: ['竹北市','竹東鎮','新埔鎮','關西鎮','湖口鄉','新豐鄉','峨眉鄉','寶山鄉','北埔鄉','芎林鄉','橫山鄉','尖石鄉','五峰鄉'],  # 新竹縣
            10: ['苗栗市','頭份市','竹南鎮','後龍鎮','通霄鎮','苑裡鎮','卓蘭鎮','造橋鄉','西湖鄉','頭屋鄉','公館鄉','銅鑼鄉','三義鄉','大湖鄉','獅潭鄉','三灣鄉','南庄鄉','泰安鄉'],  # 苗栗縣
            11: ['彰化市','員林市','和美鎮','鹿港鎮','溪湖鎮','二林鎮','田中鎮','北斗鎮','花壇鄉','芬園鄉','大村鄉','永靖鄉','伸港鄉','線西鄉','福興鄉','秀水鄉','埔心鄉','埔鹽鄉','大城鄉','芳苑鄉','竹塘鄉','社頭鄉','二水鄉','田尾鄉','埤頭鄉','溪州鄉'],  # 彰化縣
            12: ['南投市','埔里鎮','草屯鎮','竹山鎮','集集鎮','名間鄉','鹿谷鄉','中寮鄉','魚池鄉','國姓鄉','水里鄉','信義鄉','仁愛鄉'],  # 南投縣
            13: ['斗六市','斗南鎮','虎尾鎮','西螺鎮','土庫鎮','北港鎮','林內鄉','古坑鄉','大埤鄉','莿桐鄉','褒忠鄉','二崙鄉','崙背鄉','麥寮鄉','臺西鄉','東勢鄉','元長鄉','四湖鄉','口湖鄉','水林鄉'],  # 雲林縣
            14: ['太保市','朴子市','布袋鎮','大林鎮','民雄鄉','溪口鄉','新港鄉','六腳鄉','東石鄉','義竹鄉','鹿草鄉','水上鄉','中埔鄉','竹崎鄉','梅山鄉','番路鄉','大埔鄉','阿里山鄉'],  # 嘉義縣
            15: ['屏東市','潮州鎮','東港鎮','恆春鎮','萬丹鄉','長治鄉','麟洛鄉','九如鄉','里港鄉','鹽埔鄉','高樹鄉','萬巒鄉','內埔鄉','竹田鄉','新埤鄉','枋寮鄉','新園鄉','崁頂鄉','林邊鄉','南州鄉','佳冬鄉','琉球鄉','車城鄉','滿州鄉','枋山鄉','霧臺鄉','瑪家鄉','泰武鄉','來義鄉','春日鄉','獅子鄉','牡丹鄉','三地門鄉'],  # 屏東縣
            16: ['宜蘭市','頭城鎮','羅東鎮','蘇澳鎮','礁溪鄉','壯圍鄉','員山鄉','冬山鄉','五結鄉','三星鄉','大同鄉','南澳鄉'],  # 宜蘭縣
            17: ['花蓮市','鳳林鎮','玉里鎮','新城鄉','吉安鄉','壽豐鄉','光復鄉','豐濱鄉','瑞穗鄉','富里鄉','秀林鄉','萬榮鄉','卓溪鄉'],  # 花蓮縣
            18: ['臺東市','成功鎮','關山鎮','長濱鄉','池上鄉','東河鄉','鹿野鄉','卑南鄉','大武鄉','綠島鄉','太麻里鄉','海端鄉','延平鄉','金峰鄉','達仁鄉','蘭嶼鄉'],  # 臺東縣
            19: ['馬公市','湖西鄉','白沙鄉','西嶼鄉','望安鄉','七美鄉'],  # 澎湖縣
            20: ['金城鎮','金湖鎮','金沙鎮','金寧鄉','烈嶼鄉','烏坵鄉'],  # 金門縣
            21: ['南竿鄉','北竿鄉','莒光鄉','東引鄉'],  # 連江縣
            22: ['亞洲','歐洲','美洲','大洋洲','非洲']  # 國外
        }
        
        if not city or city.strip() == "" or city == "請選擇縣市":
            return False, "請選擇縣市"
        
        # Validate city
        if city not in valid_cities:
            return False, "請選擇正確的縣市"
        
        if not district or district.strip() == "" or district == "請選擇鄉鎮市區":
            return False, "請選擇鄉鎮市區"
        
        # Validate district against the selected city
        city_index = valid_cities.index(city)
        valid_districts = valid_districts_by_city.get(city_index, [])
        
        if district not in valid_districts:
            return False, f"所選鄉鎮市區不屬於{city}"
        
        if not address or address.strip() == "":
            return False, "請輸入詳細地址"
        
        return True, ""
    
    def validate_email(self, email: str) -> Tuple[bool, str]:
        """Validate email format using the same regex as select.js"""
        if not email or email.strip() == "":
            return False, "請輸入電子郵箱"
        
        # Use the same regex pattern as select.js: checkEmail function
        pattern = r'^([a-zA-Z0-9_-])+@([a-zA-Z0-9_-])+((\.[a-zA-Z0-9_-]{2,3}){1,2})$'
        if not re.match(pattern, email):
            return False, "請輸入正確的電子郵箱格式"
        
        return True, ""
    
    def get_taiwan_administrative_data(self) -> Tuple[list, dict]:
        """
        Get Taiwan administrative division data from select.js reference
        Returns: (cities_list, districts_by_city_dict)
        """
        # Taiwan cities reference from application/select.js
        cities = [
            '台北市', '新北市', '桃園市', '台中市', '台南市', '高雄市', '基隆市', 
            '新竹市', '嘉義市', '新竹縣', '苗栗縣', '彰化縣', '南投縣', '雲林縣', 
            '嘉義縣', '屏東縣', '宜蘭縣', '花蓮縣', '臺東縣', '澎湖縣', '金門縣', 
            '連江縣', '國外'
        ]
        
        # Taiwan districts reference from application/select.js - mapping by city index
        districts_by_city = {
            0: ['中正區','大同區','中山區','松山區','大安區','萬華區','信義區','士林區','北投區','內湖區','南港區','文山區'],  # 台北市
            1: ['萬里區','板橋區','新莊區','中和區','永和區','土城區','樹林區','三峽區','鶯歌區','三重區','蘆洲區','五股區','泰山區','林口區','八里區','淡水區','三芝區','石門區','金山區','汐止區','瑞芳區','貢寮區','平溪區','雙溪區','新店區','深坑區','石碇區','坪林區','烏來區'],  # 新北市
            2: ['桃園區','中壢區','平鎮區','八德區','楊梅區','蘆竹區','大溪區','龍潭區','龜山區','大園區','觀音區','新屋區','復興區'],  # 桃園市
            3: ['中區','東區','南區','西區','北區','北屯區','西屯區','南屯區','太平區','大里區','霧峰區','烏日區','豐原區','后里區','石岡區','東勢區','新社區','潭子區','大雅區','神岡區','大肚區','沙鹿區','龍井區','梧棲區','清水區','大甲區','外埔區','大安區','和平區'],  # 台中市
            4: ['東區','南區','北區','安平區','安南區','永康區','歸仁區','新化區','左鎮區','玉井區','楠西區','南化區','仁德區','關廟區','龍崎區','官田區','麻豆區','佳里區','西港區','七股區','將軍區','學甲區','北門區','新營區','後壁區','白河區','東山區','六甲區','下營區','柳營區','鹽水區','善化區','大內區','山上區','新市區','安定區'],  # 台南市
            5: ['楠梓區','左營區','鼓山區','三民區','鹽埕區','前金區','新興區','苓雅區','前鎮區','旗津區','小港區','鳳山區','大寮區','鳥松區','林園區','仁武區','大樹區','大社區','岡山區','路竹區','橋頭區','梓官區','彌陀區','永安區','燕巢區','田寮區','阿蓮區','茄萣區','湖內區','旗山區','美濃區','內門區','杉林區','甲仙區','六龜區','茂林區','桃源區','那瑪夏區'],  # 高雄市
            6: ['仁愛區','中正區','信義區','中山區','安樂區','暖暖區','七堵區'],  # 基隆市
            7: ['東區','北區','香山區'],  # 新竹市
            8: ['東區','西區'],  # 嘉義市
            9: ['竹北市','竹東鎮','新埔鎮','關西鎮','湖口鄉','新豐鄉','峨眉鄉','寶山鄉','北埔鄉','芎林鄉','橫山鄉','尖石鄉','五峰鄉'],  # 新竹縣
            10: ['苗栗市','頭份市','竹南鎮','後龍鎮','通霄鎮','苑裡鎮','卓蘭鎮','造橋鄉','西湖鄉','頭屋鄉','公館鄉','銅鑼鄉','三義鄉','大湖鄉','獅潭鄉','三灣鄉','南庄鄉','泰安鄉'],  # 苗栗縣
            11: ['彰化市','員林市','和美鎮','鹿港鎮','溪湖鎮','二林鎮','田中鎮','北斗鎮','花壇鄉','芬園鄉','大村鄉','永靖鄉','伸港鄉','線西鄉','福興鄉','秀水鄉','埔心鄉','埔鹽鄉','大城鄉','芳苑鄉','竹塘鄉','社頭鄉','二水鄉','田尾鄉','埤頭鄉','溪州鄉'],  # 彰化縣
            12: ['南投市','埔里鎮','草屯鎮','竹山鎮','集集鎮','名間鄉','鹿谷鄉','中寮鄉','魚池鄉','國姓鄉','水里鄉','信義鄉','仁愛鄉'],  # 南投縣
            13: ['斗六市','斗南鎮','虎尾鎮','西螺鎮','土庫鎮','北港鎮','林內鄉','古坑鄉','大埤鄉','莿桐鄉','褒忠鄉','二崙鄉','崙背鄉','麥寮鄉','臺西鄉','東勢鄉','元長鄉','四湖鄉','口湖鄉','水林鄉'],  # 雲林縣
            14: ['太保市','朴子市','布袋鎮','大林鎮','民雄鄉','溪口鄉','新港鄉','六腳鄉','東石鄉','義竹鄉','鹿草鄉','水上鄉','中埔鄉','竹崎鄉','梅山鄉','番路鄉','大埔鄉','阿里山鄉'],  # 嘉義縣
            15: ['屏東市','潮州鎮','東港鎮','恆春鎮','萬丹鄉','長治鄉','麟洛鄉','九如鄉','里港鄉','鹽埔鄉','高樹鄉','萬巒鄉','內埔鄉','竹田鄉','新埤鄉','枋寮鄉','新園鄉','崁頂鄉','林邊鄉','南州鄉','佳冬鄉','琉球鄉','車城鄉','滿州鄉','枋山鄉','霧臺鄉','瑪家鄉','泰武鄉','來義鄉','春日鄉','獅子鄉','牡丹鄉','三地門鄉'],  # 屏東縣
            16: ['宜蘭市','頭城鎮','羅東鎮','蘇澳鎮','礁溪鄉','壯圍鄉','員山鄉','冬山鄉','五結鄉','三星鄉','大同鄉','南澳鄉'],  # 宜蘭縣
            17: ['花蓮市','鳳林鎮','玉里鎮','新城鄉','吉安鄉','壽豐鄉','光復鄉','豐濱鄉','瑞穗鄉','富里鄉','秀林鄉','萬榮鄉','卓溪鄉'],  # 花蓮縣
            18: ['臺東市','成功鎮','關山鎮','長濱鄉','池上鄉','東河鄉','鹿野鄉','卑南鄉','大武鄉','綠島鄉','太麻里鄉','海端鄉','延平鄉','金峰鄉','達仁鄉','蘭嶼鄉'],  # 臺東縣
            19: ['馬公市','湖西鄉','白沙鄉','西嶼鄉','望安鄉','七美鄉'],  # 澎湖縣
            20: ['金城鎮','金湖鎮','金沙鎮','金寧鄉','烈嶼鄉','烏坵鄉'],  # 金門縣
            21: ['南竿鄉','北竿鄉','莒光鄉','東引鄉'],  # 連江縣
            22: ['亞洲','歐洲','美洲','大洋洲','非洲']  # 國外
        }
        
        return cities, districts_by_city
    
    def validate_email_confirmation(self, email: str, email2: str) -> Tuple[bool, str]:
        """Validate email confirmation matches"""
        if email != email2:
            return False, "兩次郵箱輸入不正確"
        return True, ""
    
    def validate_sport_type(self, sport_type: str) -> Tuple[bool, str]:
        """Validate sport type (optional field)"""
        valid_types = ["other", "其他", "running", "cycling", "swimming"]
        if not sport_type:
            return True, ""  # Optional field, default to "other"
        if sport_type not in valid_types:
            return False, "請選擇正確的運動種類"
        return True, ""
    
    def validate_channel(self, channel: str) -> Tuple[bool, str]:
        """Validate information channel (optional field)"""
        valid_channels = ["other", "其他", "facebook", "website", "friend"]
        if not channel:
            return True, ""  # Optional field, default to "other"
        if channel not in valid_channels:
            return False, "請選擇正確的信息渠道"
        return True, ""
    
    def validate_emergency_contact(self, name: str) -> Tuple[bool, str]:
        """Validate emergency contact name"""
        if not name or name.strip() == "":
            return False, "請輸入緊急聯絡人姓名"
        if len(name.strip()) < 2:
            return False, "緊急聯絡人姓名長度至少2個字符"
        return True, ""
    
    def validate_emergency_tel(self, tel: str) -> Tuple[bool, str]:
        """Validate emergency contact phone"""
        if not tel or tel.strip() == "":
            return False, "請輸入緊急聯絡人電話"
        
        # Remove spaces and hyphens
        tel_clean = re.sub(r'[\s-]', '', tel)
        
        # Accept both mobile (09xxxxxxxx) and landline (xxxxxxxx) formats
        if not (re.match(r'^09\d{8}$', tel_clean) or re.match(r'^\d{8,10}$', tel_clean)):
            return False, "請輸入正確的緊急聯絡人電話格式"
        
        return True, ""
    
    def validate_emergency_relationship(self, relationship: str) -> Tuple[bool, str]:
        """Validate emergency contact relationship"""
        if not relationship or relationship.strip() == "":
            return False, "請輸入與緊急聯絡人的關係"
        return True, ""
    
    def validate_group_id(self, group_id: str) -> Tuple[bool, str]:
        """Validate group selection"""
        if not group_id or group_id.strip() == "":
            return False, "請選擇報名組別"
        return True, ""
    
    def validate_agreement(self, agreement: bool) -> Tuple[bool, str]:
        """Validate agreement checkbox"""
        if not agreement:
            return False, "請同意活動條款"
        return True, ""
    
    def validate_all_fields(self, registration_data: Dict[str, Any], active_time: str = None) -> Dict[str, str]:
        """
        Validate all registration fields and return a dictionary of errors
        """
        errors = {}
        
        # Name validation
        is_valid, error_msg = self.validate_name(registration_data.get("name", ""))
        if not is_valid:
            errors["name"] = error_msg
        
        # Sex validation
        is_valid, error_msg = self.validate_sex(registration_data.get("sex", ""))
        if not is_valid:
            errors["sex"] = error_msg
        
        # Birthday validation
        is_valid, error_msg = self.validate_birthday(registration_data.get("birthday", ""), active_time)
        if not is_valid:
            errors["birthday"] = error_msg
        
        # Certificate type validation
        is_valid, error_msg = self.validate_certificate_type(registration_data.get("certificate_type", ""))
        if not is_valid:
            errors["certificate_type"] = error_msg
        
        # Certificate number validation
        is_valid, error_msg = self.validate_certificate_no(
            registration_data.get("certificate_no", ""),
            registration_data.get("certificate_type", "")
        )
        if not is_valid:
            errors["certificate_no"] = error_msg
        
        # Mobile validation
        is_valid, error_msg = self.validate_mobile(registration_data.get("mobile", ""))
        if not is_valid:
            errors["mobile"] = error_msg
        
        # Tel validation (optional)
        is_valid, error_msg = self.validate_tel(registration_data.get("tel", ""))
        if not is_valid:
            errors["tel"] = error_msg
        
        # Address validation
        is_valid, error_msg = self.validate_address(
            registration_data.get("city", ""),
            registration_data.get("district", ""),
            registration_data.get("address", "")
        )
        if not is_valid:
            errors["address"] = error_msg
        
        # Email validation
        is_valid, error_msg = self.validate_email(registration_data.get("email", ""))
        if not is_valid:
            errors["email"] = error_msg
        
        # Sport type validation (optional)
        is_valid, error_msg = self.validate_sport_type(registration_data.get("sport_type", ""))
        if not is_valid:
            errors["sport_type"] = error_msg
        
        # Channel validation (optional)
        is_valid, error_msg = self.validate_channel(registration_data.get("channel", ""))
        if not is_valid:
            errors["channel"] = error_msg
        
        # Emergency contact validation
        is_valid, error_msg = self.validate_emergency_contact(registration_data.get("emergency_contact", ""))
        if not is_valid:
            errors["emergency_contact"] = error_msg
        
        # Emergency tel validation
        is_valid, error_msg = self.validate_emergency_tel(registration_data.get("emergency_tel", ""))
        if not is_valid:
            errors["emergency_tel"] = error_msg
        
        # Emergency relationship validation
        is_valid, error_msg = self.validate_emergency_relationship(registration_data.get("emergency_relationship", ""))
        if not is_valid:
            errors["emergency_relationship"] = error_msg
        
        # Group ID validation
        is_valid, error_msg = self.validate_group_id(registration_data.get("group_id", ""))
        if not is_valid:
            errors["group_id"] = error_msg
        
        return errors


if __name__ == "__main__":
    # For backwards compatibility, keep the simple main function
    import sys
    
    runner = TaiwanRunnerRegistration()
    
    print("=== Taiwan Runner Registration Script ===")
    print("Use 'python main.py' for full CLI interface with validation.")
    print()
    
    # Simple demo
    active_info = runner.get_active_info()
    if active_info:
        groups = runner.get_groups()
        if groups:
            print(f"Found {len(groups)} groups. Use the CLI for full functionality.")
    
    print("\nFor full features, use:")
    print("  python main.py --help")
    print("  python main.py validate  # Validate configuration")
    print("  python main.py info      # Show event information") 
