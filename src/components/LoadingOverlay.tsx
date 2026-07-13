export default function LoadingOverlay({message='Preparing climate grid…'}:{message?:string}){return <div className="loading" role="status"><span className="spinner"/>{message}</div>}
