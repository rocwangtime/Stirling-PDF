import axios from 'axios';
import { handleHttpError } from '@app/services/httpErrorHandler';
import { setupApiInterceptors } from '@app/services/apiClientSetup';
import { getApiBaseUrl } from '@app/services/apiClientConfig';

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: getApiBaseUrl(),
  responseType: 'json',
  withCredentials: true,
  // 设置请求超时时间为 20 分钟（1200000 毫秒）
  // 用于支持大文件转换（如 PDF 转 Word），可能需要较长时间
  // 注意：实际测试中 13MB 的 PDF 转换耗时约 6 分钟，但加上网络传输和处理时间
  // 建议设置为转换时间的 2-3 倍以确保稳定性
  timeout: 1200000,
});

// Setup interceptors (core does nothing, proprietary adds JWT auth)
setupApiInterceptors(apiClient);

// ---------- Install error interceptor ----------
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    await handleHttpError(error); // Handle error (shows toast unless suppressed)
    return Promise.reject(error);
  }
);


// ---------- Exports ----------
export default apiClient;
