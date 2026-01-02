import hashlib
import hmac
import time
from decimal import Decimal
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from src.config import Config
from src.logger import TradingLogger


class BinanceClient:
    def __init__(self, config: Config, logger: TradingLogger):
        self.config = config
        self.logger = logger
        self.base_url = config.base_url
        self.session = requests.Session()
    
    def _generate_signature(self, params: Dict[str, Any]) -> str:
        query_string = urlencode(params)
        return hmac.new(
            self.config.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
    
    def _request(self, method: str, endpoint: str, params: Optional[Dict[str, Any]] = None, signed: bool = True) -> Dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        
        if params is None:
            params = {}
        
        if signed:
            params['timestamp'] = int(time.time() * 1000)
            params['signature'] = self._generate_signature(params)
        
        headers = {'X-MBX-APIKEY': self.config.api_key}
        
        try:
            if method.upper() == 'GET':
                response = self.session.get(url, params=params, headers=headers, timeout=10)
            elif method.upper() == 'POST':
                response = self.session.post(url, params=params, headers=headers, timeout=10)
            elif method.upper() == 'DELETE':
                response = self.session.delete(url, params=params, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.Timeout:
            self.logger.error("Request timeout", context={"endpoint": endpoint})
            raise ConnectionError("Request timeout - check network connection")
        except requests.exceptions.ConnectionError as e:
            self.logger.error("Connection error", context={"endpoint": endpoint, "error": str(e)})
            raise ConnectionError(f"Connection failed: {e}")
        except requests.exceptions.HTTPError as e:
            error_msg = "Unknown API error"
            error_code = 'N/A'
            try:
                error_data = response.json()
                error_msg = error_data.get('msg', error_msg)
                error_code = error_data.get('code', 'N/A')
                self.logger.error("API error", context={"endpoint": endpoint, "code": error_code, "msg": error_msg})
                
                if error_code == -2015:
                    detailed_msg = (
                        f"Invalid API-key, IP, or permissions for action (Error -2015).\n"
                        f"Possible causes:\n"
                        f"  1. API key or secret is incorrect\n"
                        f"  2. IP whitelist restriction (check your API key settings)\n"
                        f"  3. Futures trading permission not enabled on API key\n"
                        f"  4. Using testnet keys with production mode (or vice versa)\n"
                        f"  5. API key has expired or been revoked\n\n"
                        f"Current mode: {'TESTNET' if self.config.testnet else 'PRODUCTION'}\n"
                        f"Check your API key settings at: "
                        f"{'https://testnet.binancefuture.com/' if self.config.testnet else 'https://www.binance.com/en/my/settings/api-management'}"
                    )
                    raise ValueError(detailed_msg)
            except ValueError:
                raise
            except:
                self.logger.error("API error", context={"endpoint": endpoint, "status": response.status_code})
            raise ValueError(f"API error: {error_msg} (Code: {error_code})")
        except Exception as e:
            self.logger.error("Unexpected error", context={"endpoint": endpoint, "error": str(e)})
            raise
    
    def get_exchange_info(self) -> Dict[str, Any]:
        return self._request('GET', '/fapi/v1/exchangeInfo', signed=False)
    
    def get_symbol_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        exchange_info = self.get_exchange_info()
        for s in exchange_info.get('symbols', []):
            if s['symbol'] == symbol:
                return s
        return None
    
    def get_current_price(self, symbol: str) -> Decimal:
        endpoint = '/fapi/v1/ticker/price'
        params = {'symbol': symbol}
        response = self._request('GET', endpoint, params=params, signed=False)
        return Decimal(response['price'])
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: Optional[Decimal] = None,
        price: Optional[Decimal] = None,
        time_in_force: Optional[str] = None,
        stop_price: Optional[Decimal] = None,
        close_position: Optional[bool] = None,
        position_side: Optional[str] = None,
        reduce_only: Optional[bool] = None,
        **kwargs
    ) -> Dict[str, Any]:
        params = {
            'symbol': symbol,
            'side': side,
            'type': order_type,
        }
        
        if quantity is not None:
            params['quantity'] = str(quantity)
        
        if price is not None:
            params['price'] = str(price)
        
        if time_in_force:
            params['timeInForce'] = time_in_force
        
        if stop_price is not None:
            params['stopPrice'] = str(stop_price)
        
        if close_position is not None:
            params['closePosition'] = str(close_position).lower()
        
        if position_side:
            params['positionSide'] = position_side
        
        if reduce_only is not None:
            params['reduceOnly'] = str(reduce_only).lower()
        
        params.update(kwargs)
        
        return self._request('POST', '/fapi/v1/order', params=params)
    
    def cancel_order(self, symbol: str, order_id: Optional[int] = None, orig_client_order_id: Optional[str] = None) -> Dict[str, Any]:
        params = {'symbol': symbol}
        if order_id:
            params['orderId'] = order_id
        elif orig_client_order_id:
            params['origClientOrderId'] = orig_client_order_id
        else:
            raise ValueError("Either order_id or orig_client_order_id must be provided")
        
        return self._request('DELETE', '/fapi/v1/order', params=params)
    
    def get_order_status(self, symbol: str, order_id: Optional[int] = None, orig_client_order_id: Optional[str] = None) -> Dict[str, Any]:
        params = {'symbol': symbol}
        if order_id:
            params['orderId'] = order_id
        elif orig_client_order_id:
            params['origClientOrderId'] = orig_client_order_id
        else:
            raise ValueError("Either order_id or orig_client_order_id must be provided")
        
        return self._request('GET', '/fapi/v1/order', params=params)
    
    def get_open_orders(self, symbol: Optional[str] = None) -> list:
        params = {}
        if symbol:
            params['symbol'] = symbol
        return self._request('GET', '/fapi/v1/openOrders', params=params)
    
    def cancel_all_orders(self, symbol: str) -> Dict[str, Any]:
        return self._request('DELETE', '/fapi/v1/allOpenOrders', params={'symbol': symbol})

