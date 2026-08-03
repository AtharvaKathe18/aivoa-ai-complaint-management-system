import { useAppDispatch, useAppSelector } from './useAppDispatch';
import { uploadFile as uploadFileThunk } from '../store/slices/uploadSlice';
import type { UploadOut } from '../types/complaint';

/** Custom hook for file upload with progress tracking. */
export function useFileUpload() {
  const dispatch = useAppDispatch();
  const { uploading, progress, error, lastUpload } = useAppSelector((state) => state.upload);

  const uploadFile = async (file: File): Promise<UploadOut | null> => {
    const result = await dispatch(uploadFileThunk(file));
    if (uploadFileThunk.fulfilled.match(result)) {
      return result.payload;
    }
    return null;
  };

  return { uploadFile, uploading, progress, error, lastUpload };
}
